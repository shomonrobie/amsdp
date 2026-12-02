# AMSDP — O-MP33-7 Migration Application Record (`c9a2f4b8d1e7` → `amsdp`)

**Deployment record — Version 1.0 — 2 December 2026**
**Author:** Cline (agent), on the Windows development workstation driving the Ubuntu host over SSH.
**Host:** `shomonrobie-H81M-DS2` (Ubuntu, user `shomonrobie`) — `192.168.68.108`, `.clinerules` §13.
**Target database:** `amsdp` (development/demo database of record) — **not** `amsdp_demo`, not a test database.
**Authorisation:** Product Owner decisions of **2 December 2026** — Decision 1 (accept O-MP33-7) and Decision 2
(apply `c9a2f4b8d1e7` to `amsdp` under ten named safeguards, no downgrade).
**Status: APPLIED and VERIFIED on the running database. ACCEPTED by the Product Owner for the *implementation*.
This is a development/demo environment — nothing here is a production deployment or a production-readiness claim.**

**Evidence grades (`.clinerules` §7):** IMPLEMENTED = the act exists and is reachable · TESTED = the named command ran
on this host and its output is quoted · VERIFIED = an independent second artefact confirms it (catalogue read, HTTP
probe, rolled-back behavioural probe) · ACCEPTED = the Product Owner has signed it.

---

## 1. Summary

| # | Fact | Grade |
|---|---|---|
| 1 | Branch `hackathon-mvp`, working tree clean, local `HEAD` = `f8672ff` = `origin/hackathon-mvp` | VERIFIED |
| 2 | Live revision before the run: **`b8e4c1a7d930`**; `queue_entry_id` `attnotnull = t`; FK `confdeltype = 'a'` (NO ACTION) | TESTED |
| 3 | Fresh backup written and **verified** — `/home/shomonrobie/amsdp-backups/amsdp_amsdp_20261202-130556.sql.gz`, 1,708,032 B, `sha256 50a3102e…f16b`, gzip-tested, and it provably contains the **pre-migration** FK | TESTED |
| 4 | Exactly one revision applied: `b8e4c1a7d930 → c9a2f4b8d1e7`; a second `upgrade c9a2f4b8d1e7` was a **no-op** | TESTED |
| 5 | Live revision after: **`c9a2f4b8d1e7`**; `attnotnull = f`; FK `confdeltype = 'n'` and `ON DELETE SET NULL`; the two sibling FKs still `'a'`; **4 indexes, unchanged** | VERIFIED |
| 6 | Behaviour proven on the live database inside a **rolled-back** transaction: deleting the queue entry succeeds and leaves the delivery row with `queue_entry_id IS NULL` and `call_event_id = qce:qe_om33_probe:0` | VERIFIED |
| 7 | Synthetic data preserved and identical: organizations **421**, patients **2963**, queue_entries **12**, branches **265**, appointments **642**, staff_users **1725**; `queue_announcement_deliveries` still **0 rows** | VERIFIED |
| 8 | Smoke tests: **8/8** service readiness `200`, frontend `3100` `200`, queuing `/openapi.json` `200`, three protected GETs **`401`** (non-disclosing), **no** error/traceback matched in the logs, **no container restarted** | VERIFIED |
| 9 | Nothing else changed: no downgrade, no reseed, no service rebuild or recreation, no schema object other than the one column's nullability and one delete rule; the host Git checkout was **not** modified | VERIFIED |

---

## 2. The ten safeguards, and where each is answered

| # | Safeguard (owner's words) | Where answered | Result |
|---|---|---|---|
| 1 | Branch `hackathon-mvp`, clean tree, synchronised remote | §3.1 | **Satisfied** |
| 2 | Create **and verify** a fresh backup | §4 | **Satisfied** |
| 3 | Current revision is `b8e4c1a7d930` | §3.2 | **Satisfied exactly** |
| 4 | Inspect the live FK and column nullability | §3.3 | **Satisfied** — matched expectation |
| 5 | Apply **only** `c9a2f4b8d1e7` | §5 | **Satisfied** — the revision is `head`, so an explicit target cannot pull anything else in |
| 6 | Verify the new revision and `ON DELETE SET NULL` in PostgreSQL | §6 | **Satisfied** |
| 7 | Run non-destructive application smoke tests | §8 | **Satisfied** |
| 8 | Preserve all existing synthetic data | §9 | **Satisfied** — counts identical |
| 9 | No reset, reseed, drop, or unrelated data/schema change | §10 | **Satisfied** |
| 10 | Stop and report if the live schema differs or a preflight fails | §3.3, §10.2 | **Not triggered** — the schema matched the expectation; the *host checkout* divergence found in §10.2 was reported instead of silently repaired |

---

## 3. Preflight — what was read before anything was written

### 3.1 Source of truth (safeguard 1)

```
BRANCH: hackathon-mvp
HEAD:   f8672ffb25bbb2622d53e82ba50c2ed3a2c25bdb
STATUS: (clean)
remote: f8672ffb25bbb2622d53e82ba50c2ed3a2c25bdb   refs/heads/hackathon-mvp
```

### 3.2 Live revision (safeguard 3)

Read through the database container — no host client, no credential in an argument (`.clinerules` §13.3):

```
==ALEMBIC_VERSION==
 version_num
--------------
 b8e4c1a7d930
(1 row)
```

### 3.3 Live schema, read from the PostgreSQL catalogue (safeguards 4 and 10)

```
==COLUMNS== (queue_announcement_deliveries)
      attname       | attnotnull |         coltype
--------------------+------------+--------------------------
 id                 | t          | character varying
 organization_id    | t          | character varying
 branch_id          | f          | character varying
 queue_entry_id     | t          | character varying        <-- NOT NULL, as designed
 call_event_id      | t          | character varying(120)
 ...
==FOREIGN_KEYS==
 queue_announcement_deliveries_branch_id_fkey        | a | FOREIGN KEY (branch_id) REFERENCES branches(id)
 queue_announcement_deliveries_organization_id_fkey  | a | FOREIGN KEY (organization_id) REFERENCES organizations(id)
 queue_announcement_deliveries_queue_entry_id_fkey   | a | FOREIGN KEY (queue_entry_id) REFERENCES queue_entries(id)
==INDEXES_ON_TARGET==   4: idx_queue_announcement_entry, idx_queue_announcement_org_time,
                            queue_announcement_deliveries_call_event_id_key, ..._pkey
==DELIVERY_ROWS==  0 rows
```

Three facts decided that the run could continue: the catalogue FK name is exactly the one the migration discovers
(`queue_announcement_deliveries_queue_entry_id_fkey`), its rule is `'a'` (what the migration replaces), and the table
holds **0 rows**, so no orphan-refusal path could trigger. The other two FKs are `'a'` and the migration does not
touch them — re-read afterwards in §6.

---

## 4. Backup, and how it was verified (safeguard 2)

Written by the procedure of record, `_tools/pg_backup.sh` (container-matched `pg_dump`, credentials from the host's
gitignored `.env`, never echoed):

```
==> Backing up 'amsdp' via container amsdp-db-1 ...
==> Backup written: /home/shomonrobie/amsdp-backups/amsdp_amsdp_20261202-130556.sql.gz
    compressed 1708032   uncompressed 8868985   ratio 80.7%
organizations=421
patients=2963
```

Verification — a backup that has not been read is a hope, not a recovery path:

| Check | Command | Result |
|---|---|---|
| Integrity | `gzip -t` | **GZIP_OK** |
| Size / digest | `ls -l`, `sha256sum` | 1,708,032 B · `50a3102e402d4b29ff988690654d8d3b072155e722e10851711f4e0bf913f16b` |
| Schema captured | `grep -c 'CREATE TABLE'` | **34**, with **34** `COPY` blocks |
| **Predates the migration** | `grep 'queue_entry_id_fkey'` · `grep -c 'ON DELETE SET NULL'` | `ADD CONSTRAINT … FOREIGN KEY (queue_entry_id) REFERENCES public.queue_entries(id);` — **no delete rule** · **0** occurrences of `SET NULL` |
| Holds the live revision | `grep -A2 'COPY public.alembic_version'` | `b8e4c1a7d930` |

The dump therefore restores the **exact pre-migration state** of the exact database. The output directory is outside
the repository (`/home/shomonrobie/amsdp-backups/`), so no untracked artefact was added to the host's Git tree.

---

## 5. The application (safeguard 5)

### 5.1 Why Alembic ran from a scratch tree, not from the host checkout

The running services are **baked images** (`build:` in `docker-compose.yml`, no source bind-mounts), and the host's Git
checkout is **41 commits behind** `f8672ff` — §10.2 records that divergence and why it was *not* "fixed" here. Pulling
it forward was unnecessary and would have been an unrequested change to the host.

Instead the exact commit under test was delivered as a read-only snapshot and Alembic ran against it with the host's
existing virtualenv. **No container was rebuilt, recreated or restarted; no image was replaced.**

| Element | Value |
|---|---|
| Code delivered | `git archive --format=tar f8672ff backend` from the clean Windows tree |
| Archive integrity | local `sha256 106da4a50a5010dc24c393c7d4deae8752db620a60b5f49d6bbacc11823b06b3` = remote sha256, 2,990,080 B |
| Extracted to | `/tmp/amsdp-c9a2/backend` (outside the repository) |
| Migration file present | `alembic/versions/c9a2f4b8d1e7_announcement_delivery_entry_set_null.py`, 11,673 B |
| Runner | `/home/shomonrobie/amsdp/.venv/bin/alembic` — **alembic 1.20.1**, SQLAlchemy **2.1.8**, psycopg2 **2.9.13** |
| DSN | `postgresql+psycopg2://amsdp:***@127.0.0.1:5433/amsdp` — loopback on the host, the documented path (`.clinerules` §13.3); password from `.env`, masked in every output |

### 5.2 The command and its output

```
=== HEADS IN THIS TREE ===
c9a2f4b8d1e7 (head)
=== CURRENT, BEFORE ===
b8e4c1a7d930
=== APPLYING EXACTLY c9a2f4b8d1e7 ===
INFO  [alembic.runtime.migration] Context impl PostgresqlImpl.
INFO  [alembic.runtime.migration] Will assume transactional DDL.
INFO  [alembic.runtime.migration] Running upgrade b8e4c1a7d930 -> c9a2f4b8d1e7, announcement_delivery_entry_set_null
=== CURRENT, AFTER ===
c9a2f4b8d1e7 (head)
=== IDEMPOTENCY: the same command again must change nothing ===
INFO  [alembic.runtime.migration] Context impl PostgresqlImpl.
INFO  [alembic.runtime.migration] Will assume transactional DDL.
```

The idempotency run emitted **no** `Running upgrade` line: the revision is `head`, so the explicit target
`upgrade c9a2f4b8d1e7` cannot apply any other revision, and re-running it is a no-op. **No downgrade was run.**

---

## 6. Post-application verification, read back from PostgreSQL (safeguard 6)

```
==ALEMBIC_VERSION_STORED==
 c9a2f4b8d1e7
==COLUMN_NULLABILITY_EXPECT_f==
    attname     | attnotnull
----------------+------------
 queue_entry_id | f                          <-- nullable now
==FOREIGN_KEYS_EXPECT_queue_entry_id_n_others_a==
 queue_announcement_deliveries_branch_id_fkey        | a | FOREIGN KEY (branch_id) REFERENCES branches(id)
 queue_announcement_deliveries_organization_id_fkey  | a | FOREIGN KEY (organization_id) REFERENCES organizations(id)
 queue_announcement_deliveries_queue_entry_id_fkey   | n | FOREIGN KEY (queue_entry_id) REFERENCES queue_entries(id) ON DELETE SET NULL
==INDEXES_UNCHANGED_EXPECT_4==
 index_count = 4 ; idx_queue_announcement_entry, idx_queue_announcement_org_time,
                    queue_announcement_deliveries_call_event_id_key, queue_announcement_deliveries_pkey
```

`confdeltype = 'n'` is PostgreSQL's internal code for `ON DELETE SET NULL`; the constraint **name** is unchanged, which
means the drop/re-add was done on the discovered name and not on a guess. The two sibling foreign keys are still `'a'`,
and all four indexes — including the B-tree on `queue_entry_id` — survive untouched, exactly as the migration's design
claimed (all-NULL keys are already omitted from a B-tree, so no index change was owed).

A by-product worth recording: the same catalogue read that had listed `queue_entry_id` among the **NOT NULL, no-default**
columns before the run no longer lists it afterwards —
`id, organization_id, call_event_id, requested_by, requested_at`. The column's constraint changed and nothing else did.

---

## 7. Runtime behaviour, proven on the live database inside a rolled-back transaction

Safeguard 7 asks for *non-destructive* smoke tests. A catalogue read proves the DDL; it does not prove the **behaviour**.
So the delete rule was exercised against the live database inside an explicit transaction that was **rolled back** —
nothing persisted, and the rollback is itself proven below.

```
==PICK_A_LIVE_ORGANIZATION_BRANCH_DOCTOR_TRIPLE==
 m9b-org | m9b-br | m9b-doc
==BEGIN_ROLLED_BACK_PROBE==
BEGIN
INSERT 0 1   (probe patient)
INSERT 0 1   (probe queue entry)
INSERT 0 1   (probe delivery, referencing it)
==BEFORE_DELETE_EXPECT_A_REFERENCE==
 qad_om33_probe | has_entry = t | qce:qe_om33_probe:0
DELETE 1     <-- the delete that a NO ACTION rule refused before this migration
==AFTER_DELETE_EXPECT_nulled_ROW_KEPT==
 qad_om33_probe | fk_nulled = t | qce:qe_om33_probe:0
==THE_ENTRY_IS_GONE_EXPECT_0==
 entry_rows = 0
ROLLBACK
==ROLLED_BACK_PROOF_EXPECT_0_0_0==
 probe_orgs = 0 ; probe_patients = 0 ; probe_deliveries = 0
==LIVE_COUNTS_UNCHANGED==
 organizations 421 · patients 2963 · queue_entries 12
```

Two things this proves that no earlier run could: the queue-entry delete **succeeds** where it used to raise a foreign-key
violation, and the delivery row **survives with `queue_entry_id IS NULL`** while `call_event_id` still carries
`qce:qe_om33_probe:0` — the entry identity the row was designed to retain after the reference is cleared.

---

## 8. Application smoke tests (safeguard 7)

Non-destructive, read-only, against the running stack — **no request wrote anything**, and no credential was created:

```
=== READINESS 8110-8117 (code seconds) ===
8110 200 0.0955 | 8111 200 0.0428 | 8112 200 0.0215 | 8113 200 0.0226
8114 200 0.0240 | 8115 200 0.0267 | 8116 200 0.0301 | 8117 200 0.0306
=== FRONTEND 3100 ===   200 0.0276
=== QUEUING OPENAPI ===  200        (route table loads against the migrated schema)
=== PROTECTED GETs, UNAUTHENTICATED ===
401 /api/v1/queue          401 /api/v1/queue/history       401 /api/v1/queue/displays
=== ERROR SCAN IN RUNNING LOGS ===   NO_ERRORS_MATCHED
```

The queuing service is the one that owns both the migrated table and the changed `announcements.py`; it answers `401`
on its protected GETs — authenticated-and-refused, non-disclosing — and `/openapi.json` builds, which means the SQLAlchemy
models import cleanly against the new schema. `docker compose ps` afterwards showed **ten containers, all healthy** with
their original creation ages (41 h / 43 h / 2 d / 5 d) — proof none was restarted by this work.

**One honest limitation.** The running images predate `f8672ff`, so these smoke tests exercised the **older application
code against the newer schema**. That is precisely the compatibility direction that matters for a forward-only
migration: an older binary must keep working on a new schema. They do not prove the new code runs, and this record does
not claim it — the new code was proven by CI run 82 instead.

---

## 9. Data preservation (safeguard 8)

Read before and after, from the same database:

| Table | Before | After | Verdict |
|---|---|---|---|
| organizations | 421 | **421** | identical |
| patients | 2 963 | **2 963** | identical |
| queue_entries | 12 | **12** | identical |
| branches | 265 | **265** | identical |
| appointments | 642 | **642** | identical |
| staff_users | 1 725 | **1 725** | identical |
| queue_announcement_deliveries | 0 | **0** | identical |

`branches`, `appointments` and `staff_users` were not in the preflight read, so they are verified against the deployment
of record (`docs/deployment/AMSDP_Readiness_Recovery_and_Authorised_Migration_Run_V1.0.md` §1, row 5: 642 / 421 / 265 /
601 / 1 725 / 11 / 20 490 — note it recorded `queue_entries = 11`; the live count is **12**, one more than that
November record, which is a **documents-versus-runtime difference predating this task**, not something this migration
did). Everything the run itself could observe is identical before and after, and the rolled-back probe left zero rows
behind in every table it touched.

---

## 10. What was deliberately not done, and the divergences found

### 10.1 Not done (safeguard 9)

| Not done | Why |
|---|---|
| **Downgrade** | Prohibited by the owner's instruction. The migration's downgrade *is* written and CI-tested, but it was not run here. |
| Reseed, reset, drop, truncate | Outside the authorisation; data preservation is safeguard 8. |
| Service rebuild / recreation / restart | Not authorised and not required: the schema change is forward-compatible with the running images (§8). Rebuilding nine images is a deployment act of its own. |
| Any second migration | The target was explicit and is `head`; nothing else was applied. |
| Applying the two *earlier* pending revisions | They are already in the live chain: `alembic_version` was `b8e4c1a7d930` and moved by exactly one step. Whatever the register called "the two earlier pending revisions" was already applied before this window. |
| Moving the host Git checkout | See §10.2. |
| Editing `docs/` on the host | All documentation was written on the Windows workstation and published through Git (§13). |

### 10.2 Divergence found on the host — reported, not repaired

The host checkout is **not** at the published head, and it is not clean:

```
$ git -C /home/shomonrobie/amsdp rev-parse HEAD
ed7239f3ddb4ec63fb01fb81d7c52f85c41ee714      # 41 commits behind f8672ff; an ancestor of it
$ git status --porcelain
 M backend/queuing/slip.py
?? docs/deployment/AMSDP_O1_Persistent_Netfilter_Recovery_Proposal_V1.0.md
?? docs/deployment/AMSDP_Readiness_Recovery_and_Authorised_Migration_Run_V1.0.md
```

- The uncommitted `slip.py` change is the local form of the launcher-import fallback that is **already committed
  upstream** as `2392b20 fix(queuing): resolve the queue-scope helper in both launch modes`; `HEAD`'s copy of the file
  contains the same `except ImportError` branch. It carries **no work that does not exist in the published tree**, but it
  is someone else's uncommitted state, so it was left exactly as found (`.clinerules` §9, §14.2 — never destroy
  another's uncommitted work to tidy a tree).
- Two **untracked** documents live only on the host: the O-1 netfilter proposal (marked `PROPOSED — NOT IMPLEMENTED`)
  and the November readiness/migration run record. They are **not** in the repository of record and were not touched,
  moved or copied into it by this task. Their ownership and destination are an open item, not a decision this record
  can take.
- **Operational consequence, stated plainly:** because the host checkout lacks the `c9a2f4b8d1e7` revision file,
  `alembic current` **run from the host checkout** cannot resolve the live revision until that checkout is brought
  forward. The database is at `c9a2f4b8d1e7`; the host tree is not. This is a *checkout* lag, not schema drift, and it
  disappears at the next authorised sync + rebuild window (§12, item 1).

---

## 11. Statuses, kept deliberately separate

The Product Owner asked that the code grades and the deployment fact not be conflated. They are not:

| Dimension | Status | Evidence |
|---|---|---|
| **O-MP33-7 implementation** | **IMPLEMENTED** | five files in `f8672ff`; the revision is reachable at `head` |
| **Tests** | **TESTED** | 17 contract tests locally; 6 behavioural tests and all 36 new tests in CI run 82 → 1780 passed, 0 skipped |
| **CI verification** | **VERIFIED** | run 82 applied the revision to a disposable PostgreSQL 16 and read `confdeltype = 'n'` back |
| **Product Owner acceptance** | **ACCEPTED** — 2 December 2026 | Decision 1; recorded in register §57 and Docs Index tenth addendum |
| **Applied to `amsdp`** | **APPLIED** — 2 December 2026, revision `c9a2f4b8d1e7` | §5 (the run), §6 (the catalogue) |
| **Runtime verification on `amsdp`** | **VERIFIED** | §6, §7, §8, §9 |
| **Production readiness / deployment** | **NOT CLAIMED** | development/demo environment; no release statement is made |

**MP-33 overall — for Product Owner review.** MP-33 is now complete **on evidence** per this record. The remaining items
are decisions, not work:

| Item | State | What closes it |
|---|---|---|
| O-MP33-6 | IMPLEMENTED · TESTED · VERIFIED · **NOT ACCEPTED** | Product Owner acceptance |
| O-MP33-7 | IMPLEMENTED · TESTED · VERIFIED · **ACCEPTED** · **APPLIED** · runtime-VERIFIED | closed on acceptance — done |
| O-MP33-1…O-MP33-5 | closed (§51–§56) | done |
| MP-33 | **OPEN — for Product Owner review** | acceptance decision only |

No claim of production readiness is made here, and none is implied.

---

## 12. Open items this record raises

1. **Host checkout and images lag the database.** `/home/shomonrobie/amsdp` is 41 commits behind with one uncommitted
   file and two untracked documents (§10.2), and the nine running images are older still. Bringing them forward —
   `git fetch` (the host has **no** GitHub credentials, so a bundle or an owner-side pull is required), then
   `docker compose build` + `up`, then a readiness sweep — is a **separate deployment act needing approval**. Until then
   the database is one revision ahead of the running code, which is safe but not tidy.
2. **The migration's own docstring is now stale.** It states that "the Product Owner's approval covers *implementing*
   it, not applying it to the Ubuntu host". That was true when the file was written and is no longer. The revision is
   already applied, so the file was **not rewritten**; a dated status note was appended to the module docstring so the
   original statement stays auditable (register §57).
3. **Two "earlier pending revisions" were never pending.** Any wording that listed two further revisions as awaiting
   application is superseded: a linear chain sitting at `b8e4c1a7d930` had every ancestor applied, and this run moved
   exactly one step from there.
4. **`queue_announcement_deliveries` is empty on this database**, so the new rule has no historical rows to protect yet.
   The rolled-back probe (§7) is the only proof of the rule on this host until real announcement rows accumulate.
5. **Retention policy remains intentionally absent** (BR §39.8): nothing purges these rows automatically, and this
   deployment introduces no purge.

---

## 13. Governance, skills, and reproduction

**Governance applied (`.clinerules` §4 routing).** *Deployment / infrastructure / database access* — `.clinerules` §13
(the two machines, ports, "synthetic data is not disposable", discover-before-you-operate, the ban on pointing
destructive tests at `amsdp`), §14.1–§14.2 (publication workflow and git safeguards), and the procedure of record
`docs/implementation/AMSDP_Windows_Ubuntu_Development_and_Deployment_Runbook_V1.0.md` **Amendment A-1**.
*Database schema / migrations* — `saas-multitenant-data.md` §4–§5 as adapted, Business Rules §39.8, and the
forward-only, idempotent rule of `.clinerules` §3. *Audit / data integrity* — `saas-observability.md` as adapted: the
runtime probe was read-only and rolled back, so **verification fabricated no audit row**. *Documentation* — §11 output
location (this folder) and §12 reading policy.

**Skills:** **none installed** in this workspace (`.clinerules` §5, re-verified). None is claimed.

**Safeguards worth naming explicitly.** No secret was printed: the DSN was masked in every line of output and the
password was read from the host's gitignored `.env` inside the shell, never as a command argument. No `.env` content,
token or credential appears in this document. No tenant or scope logic was touched, so the `organization_id` tenant key
and the fail-closed 404 rules are unaffected.

**Reproduction — the exact command set.** Six small scripts were used, kept outside the repository at `/tmp/amsdp-ops/`
on the host and mirrored on the workstation at `C:\Users\Public\amsdp-ops\`: `00_discover.sh` (read-only discovery),
`01_backup.sh` (§4), `02_apply.sh` (§5), `03_verify.sh` (§6, §9), `05_probe.sh` (§7), `04_smoke.sh` and
`06_auth_probe.py` (§8). They are operational scratch, not deliverables — nothing was added to the repository's
`scripts/`. Re-running `02_apply.sh` today is a no-op, because the revision is `head`.

**Where this was written.** `docs/deployment/` per `.clinerules` §11 — the folder that already holds the November
migration run record this document sits beside. No file was moved, renamed or deleted, so **no migration-manifest entry
is due**. Registered by Docs Index tenth addendum.

<!-- End of record. -->
