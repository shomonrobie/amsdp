# AMSDP — `branch.updated` Audit Snapshot Correction (O-DPICK1-1) — Implementation Report V1.0

**Date:** 2026-12-05 · **Branch:** `hackathon-mvp` · **Commit:** `eb6a6de1dedc924e81a000f8aa1fa585e4fcbdf0`
**Status:** **IMPLEMENTED + TESTED** on the Windows development workstation. **Not DEPLOYED. Not ACCEPTED.**
**Scope:** one defect, one handler, one new test module. No database write, no migration, no schema change, no
branch status change, no Ubuntu deployment.

---

## 1. The finding, confirmed

`PATCH /api/v1/branches/{branch_id}` (`backend/organization/main.py`) applied the requested fields to the ORM
row **first** and built the audit event **afterwards**, so the `before` dictionary it wrote was read from an
already-mutated object:

```python
        for field in ("name", "address", "phone", "status"):   # row mutated here
            val = getattr(data, field, None)
            if val is not None:
                setattr(branch, field, val)
        record_audit(...,
            before={"name": branch.name, "status": branch.status},   # already the NEW values
            after={"name": branch.name, "status": branch.status})
```

Consequences, in the order they matter:

1. **Every** `branch.updated` event the service has ever written — not only a status change — carried the
   post-change values in both halves of the record. `before == after` was the normal case, including when
   something really did change.
2. The trail could not answer the question an audit trail exists to answer: *what was this branch before?*
   A retirement performed with the defect in place would have produced an event reading `status: active → active`
   — the exact evidence the D-PICK-1 assessment (§7 step 2) relies on to prove the retirement happened.
3. The defect was in **event composition**, not in authorization, validation or persistence: the branch row
   itself always ended up correct. `.clinerules` §3 requires a truthful append-only trail, and this made a
   compliance claim untrue without any row being deleted.

The reported line numbers (`~343–350`) were correct at `dcfdee8`; the current source was read rather than
trusted, and the defect was present exactly there (`update_branch`, handler body lines 359–388 at the published
revision).

**Defect evidence, captured before the fix** — the focused regression test run against the unmodified handler:

```
E   AssertionError: the event's before payload is not the state the row
held before the PATCH — the snapshot was taken after the mutation
E   assert {'name': 'Post-change Branch', ...}
       == {'name': 'Pre-change Branch', ...}
E     Differing items:
E     {'name': 'Post-change Branch'} != {'name': 'Pre-change Branch'}
```

That is the event's `before` payload (`Post-change Branch`) compared with the branch row as read from
PostgreSQL *before* the request (`Pre-change Branch`).


---

## 2. What changed, and why it fixes the timing

`backend/organization/main.py`:

* **`_BRANCH_AUDITED_FIELDS = ("name", "address", "phone", "status")`** — one list, used both by the update
  loop and by the snapshot, so the fields that can change and the fields that are audited cannot drift apart.
  Identity columns (`id`, `organization_id`, `created_at`) are deliberately excluded: they never move in this
  handler, and the event's own columns already name the entity, its tenant and its time.
* **`_branch_snapshot(branch)`** — reads those four fields from the ORM row. Called **twice**: once before the
  loop and once after it. This is the whole fix; the timing of the first call is what the defect was.
* **`before = _branch_snapshot(branch)` before the `setattr` loop**, then the loop, then `session.flush()`, then
  `record_audit(..., before=before, after=_branch_snapshot(branch))`, then `session.commit()`.

`session.flush()` is the order `scheduling` already uses for `schedule.updated`
(`backend/scheduling/main.py:368-382`): the `after` half is read from a state the database has accepted rather
than from pending Python attributes. It changes no outcome — a flush failure rolls back exactly as a commit
failure did — and it makes this handler's audit composition match the established one.

**Field selection — an explicit contract note.** The old payload carried `{name, status}`. It now carries
`{name, address, phone, status}`: the endpoint's full mutable set. Keeping `name`/`status` alone would have left
a phone-only or address-only update recorded as `before == after`, which is the same untruth in a narrower form;
`address` and `phone` are business contact fields this service already returns from `GET /api/v1/branches/{id}`
and are not personal data about a patient. **Both existing keys are retained**, so anything reading
`before["name"]` or `before["status"]` keeps working; the payload only gains keys. No audit action name, target
type, actor or branch column changed.

---

## 3. What deliberately did not change

| Behaviour | Before | After | Evidence |
|---|---|---|---|
| Capability required | `branch.manage` | unchanged | `test_caller_without_branch_manage_gets_403_and_no_event` |
| Tenant check | `require_org_access(branch.organization_id)` | unchanged | `test_foreign_tenant_branch_is_a_404_and_is_left_untouched` |
| Missing branch | 404 | unchanged | `test_missing_branch_is_a_404_and_writes_no_event` |
| Accepted `status` values | any string (no enum) | unchanged — no new status policy | the multi-field test sets `inactive` and it is persisted |
| Response body | `_branch_to_dict(branch)` | unchanged | 200 assertions in every write test |
| No-op update (empty body) | one `branch.updated` event | **still one event**, now reading `before == after` because nothing moved | `test_no_op_update_is_still_audited_and_reads_as_no_change` |
| Invalid body | 422 from FastAPI, no `branch.updated` | unchanged | `test_invalid_body_writes_no_branch_updated_event` |
| Transaction | one session; the audit row commits with the update | unchanged | `test_a_failed_audit_write_leaves_no_partial_update` |

No event was added, renamed or removed, and **no status-transition policy was invented** — retiring a branch is
still `{"status": "inactive"}`, a supported, permissioned, audited call.

---

## 4. Branch-update paths examined

| Path | Kind | Same defect? | Action |
|---|---|---|---|
| `organization/main.py` `update_branch` (`PATCH /api/v1/branches/{id}`) | the only writer of a `branch.updated` event | **yes** | **fixed here** |
| `organization/main.py` `update_org` (`PATCH /api/v1/orgs/{id}`) | `organization.updated` | **yes — same shape** | **not changed**: a different audit contract, outside this work package (open item **O-DPICK1-1b**) |
| `organization/main.py` `create_branch` | `branch.created` | no — `after` only, correct by construction | unchanged |
| `organization/doctor_name_announcement.py` `update_branch_policy` | `doctor_name_announcement_config.branch_updated` | no — snapshots `before` in a helper first | unchanged (different contract) |
| `organization/facility.py` (floors, departments, rooms) | writes facilities, not `branches` | n/a | unchanged |
| `seed/seed_demo.py` (`setattr(branch, key, value)`) | seed-tool refresh, not an API path and not an audit path | n/a | unchanged |
| `appointment`, `identity`, `queuing`, `scheduling`, `doctor`, `common/*` | read `branches`, never update them | n/a | unchanged |

`grep -r 'branch\.updated'` matches exactly one emitter before and after this change, so there was no second
branch-update audit path to correct.


---

## 5. Regression coverage

`backend/organization/tests/test_branch_update_audit.py` — 10 tests, new module, three classes. It is classed
**destructive** by `backend/conftest.py` (it imports `purge_org`), so it refuses to start without
`AMSDP_TEST_MODE=destructive` and a confirmed test target (D-PICK-2), and it purges only its own
`o-dpick1-org` / `o-dpick1-other` tenants. Reference rows (organizations, branches, staff users) are left in
place, as the suite's convention requires, because the audit trail references them.

The oracle is independent of the implementation: `_persisted()` reads the four mutable fields from PostgreSQL in
a fresh session **before** and **after** the request, and the assertions compare the event's stored JSON to
those two observations field for field. That is what proves *when* the snapshot was taken — asserting that two
dictionaries merely differ would have passed against the defect.

| # | Test | Scenario it pins down |
|---|---|---|
| 1 | `test_before_snapshot_is_taken_before_the_mutation` | the required explicit proof: `before` equals the row as read *before* the PATCH, `after` equals the row read *after* it, and the two differ |
| 2 | `test_every_changed_field_appears_in_both_snapshots` | name + address + phone + status changed in one call; each value is accurate on its own side |
| 3 | `test_unchanged_fields_are_identical_in_both_snapshots` | a rename leaves address, phone and status identical in both halves (fields are real values, not column defaults) |
| 4 | `test_the_event_names_the_entity_tenant_and_actor` | `service`, `target_type`, `organization_id`, `branch_id`, `actor_id`, `actor_role` |
| 5 | `test_no_op_update_is_still_audited_and_reads_as_no_change` | the established no-op contract: still exactly one event, and it reads `before == after` |
| 6 | `test_invalid_body_writes_no_branch_updated_event` | 422 writes no successful-update event and changes nothing |
| 7 | `test_missing_branch_is_a_404_and_writes_no_event` | 404, no event |
| 8 | `test_foreign_tenant_branch_is_a_404_and_is_left_untouched` | cross-tenant is a non-disclosing **404**, row untouched, no event by that actor |
| 9 | `test_caller_without_branch_manage_gets_403_and_no_event` | authorization failure: 403, row untouched, no event |
| 10 | `test_a_failed_audit_write_leaves_no_partial_update` | `record_audit` raising leaves the branch **un**changed — no partially committed update |

Four of the ten (#1, #2, #3, #5) **failed against the unmodified handler** and pass after the fix, which is what
makes them regression tests rather than descriptions.

**Why no assertion counts audit rows in the refusal tests.** The service installs a denial-audit hook
(`install_denial_audit(app, "organization")`) that records refusals as `request.denied`. A refused call therefore
legitimately adds an audit row of *that* action; every "no event" assertion names the `branch.updated` action so
it cannot pass or fail for the wrong reason.

---

## 6. Verification — commands, exit codes, counts

Environment: Windows workstation, `_tools/amsdp_test_db_env.ps1`, target **`amsdp_test`** on the Ubuntu host.
Identity proved *from inside the connection* before the first test, not from the variable:

```
connected database = amsdp_test; alembic revision = d1a4c7e92b38
```

`d1a4c7e92b38` is a head of the forward-only chain and no `alembic upgrade` was run — the probe is read-only.

| Command | Result |
|---|---|
| `pytest organization/tests/test_branch_update_audit.py -q` **before** the fix | **4 failed, 6 passed** (exit 1, 25.61 s) |
| `pytest organization/tests/test_branch_update_audit.py -q` **after** the fix | **10 passed** (exit 0, 23.57 s) |
| `pytest organization/tests audit/tests tests/test_denial_audit.py tests/test_denial_audit_contract.py tests/test_doctor_scope_isolation.py tests/test_dashboard_org_scope.py tests/test_schedule_audit_coverage.py scheduling/tests/test_schedule_audit.py -q --tb=line` | **306 passed** (exit 0, 328.77 s) |
| `pytest --collect-only -q` | **2,237 tests collected** (exit 0, 2.19 s) — was 2,227, i.e. +10 = this module; nothing broken at import |

**Unexecuted, stated plainly:**

* The whole 2,237-test backend suite as one selection was **not** run — only the 306-test organization / audit /
  denial-audit / isolation / scheduling-audit set. Those are the modules that exercise this handler and the audit
  contract; a full-suite run remains outstanding (CI runs it).
* **Frontend** tests and build were **not** run: no frontend file was touched.
* **CI** was not triggered from this workstation; its result is unverified until the pushed commit completes a run.
* No browser or live-API verification was performed: the Ubuntu host runs a different revision and deploying it
  is outside this work package.

---

## 7. Files and measured diff

**Code layer — commit `eb6a6de`, measured with `git diff --cached --stat`, not estimated:**

| File | Change |
|---|---|
| `backend/organization/main.py` | modified, **+32 / −3** |
| `backend/organization/tests/test_branch_update_audit.py` | new, **321 lines** |
| **Total** | **2 files changed, 353 insertions(+), 3 deletions(−)** |

**Documentation layer** — this report, register §94, Docs Index Revision 140 and the D-PICK-1 assessment's
open-item update. Its measured figures are recorded in register §94 and in Docs Index Revision 140 *in the commit
that carries this text*, because a document cannot state the diffstat of the commit it is part of.

No file was moved, renamed or deleted, so **no migration-manifest entry** is required (`.clinerules` §11). This
report is new; the collision check is recorded in Docs Index Revision 140.

---

## 8. Database and deployment boundary

* **No write of any kind** to `amsdp` (the development/demo database of record) or `amsdp_demo`. Neither was
  contacted by this work.
* The only database contacted was **`amsdp_test`**, the dedicated test database, whose identity was proved
  in-connection (`select current_database()` → `amsdp_test`) before the first test. Its schema was **not**
  migrated: the probe reported revision `d1a4c7e92b38`, already a head.
* **No migration, no DDL, no seed, no reset, no destructive cleanup, no database repair.** The schema did not
  need to change — the defect was in the handler, and the `audit_events` columns (`before`, `after`, `JSON`) were
  already sufficient.
* **The live Uttara branch was not touched.** `907face5-2ae0-4e26-9830-81773292ecfb` is still `active`; its
  status was not changed, and no other live branch was written, deactivated, deleted or reassigned.
* **Nothing was deployed.** The Ubuntu host still runs `8384ef6`; no image was rebuilt, no service restarted.
* The new module purges only its own test tenants' business rows; the reference rows it creates stay, because
  the append-only trail references them.

---

## 9. Governance and skill compliance (`.clinerules` §6)

**Routing (§4).** The task spans three rows: *Backend API / service endpoints*
(`saas-application-security.md`, adapted), *Multi-tenant data, org/branch isolation*
(`saas-multitenant-data.md`, adapted) and *Audit / data integrity / reporting*
(`saas-observability.md`, adapted — redaction and denial recording).

**Documents and sources read in this session** (§12): `.clinerules` several times (§3 non-negotiables, §4, §5,
§6, §7, §9, §11, §13, §14); `backend/organization/main.py`; `backend/common/audit.py`; `backend/common/models.py`
(`AuditEvent`, `Branch`); `backend/common/test_safety.py`; `backend/conftest.py`;
`backend/tests/amsdp_test_support.py`; `backend/organization/tests/test_organization.py`;
`backend/scheduling/main.py` (`schedule.updated` as the convention of record);
`docs/audit/AMSDP_Uttara_Branch_Retirement_Impact_Assessment_V1.0.md`; register §93 and the Docs Index
Revision 139 block, for the format of this record. The Docs Index was consulted rather than asked for.

**Skills.** §5: **no skill packages are installed** in this workspace (no `.clinerules/skills/`,
`.claude/skills/` or repo `skills/`, and no Cline skill configuration), so no skill was used and none is claimed.
The governance documents above were applied instead, exactly as §4 routes them.

**Evidence that their instructions were followed:**

* §3 *no secrets* — the test-environment script puts the password in a process variable only; nothing here
  quotes a credential, and the identity probe printed a database name and a revision, nothing else.
* §3 *server-side enforcement; cross-tenant fails closed with 404* — asserted, not assumed (tests #8 and #9); the
  fix leaves `require_permission("branch.manage")` and `require_org_access` untouched and in the same order.
* §3 *audit append-only; denials recorded* — no audit row was updated or deleted; the change makes the trail
  truthful; the denial hook still records refusals as `request.denied`.
* §3 *every schema change ships as a forward-only migration* — **no schema change was made**, so none was needed.
* §7 *evidence standard* — IMPLEMENTED / TESTED / VERIFIED / DEPLOYED / ACCEPTED are separated in §11, and the
  unexecuted checks are named in §6 instead of being implied.
* §13 *database rules* — dedicated test database only; identity proved from inside the connection; no destructive
  act against `amsdp` or `amsdp_demo`; no migration of the test database.
* §13.5 *synthetic data does not make a database disposable* — the new module purges only its own tenants; the
  protected-tenant refusal is inherited from `purge_org`, not bypassed.
* §14 *publication workflow* — staging by explicit path (never `git add -A`), staged diff reviewed, measured
  diffstat recorded, no force-push, no history rewrite, remote verified with `git ls-remote`.

**Deviations, recorded rather than concealed:**

1. **An open audit defect outside this work package**: `update_org` (`organization/main.py`) builds `before`
   after its own `setattr` loop — the same shape as the defect fixed here, for `organization.updated`. It is
   **not** fixed: a different audit contract, and general audit refactoring is excluded from this task. Raised as
   **O-DPICK1-1b** (§10).
2. **The audit payload gained two keys** (`address`, `phone`) beyond the previous `{name, status}`. A deliberate
   widening of the snapshot, argued in §2 — not an incidental change — with both previous keys retained.

**Unresolved.** No test failed. The unexecuted items in §6 are limitations of this package, not failures.

---

## 10. Remaining open items

| ID | Item | Consequence |
|---|---|---|
| **D-PICK-1** | Retire the stray Uttara branch — **proposal only, awaiting the Product Owner's approval of the exact `PATCH`** | unchanged by this work: the fix makes the resulting audit row truthful; it does not authorise the call |
| **O-DPICK1-1b** | `update_org` has the same snapshot-timing defect for `organization.updated` | an org update's audit row claims the change already happened; needs its own work package |
| **O-DPICK1-2** | The stray branch's creator (`98d54aea-…`) is absent from `staff_users` | provenance cannot be reconstructed from the data alone |
| **O-DPICK1-3** | `list_branches` does not filter `status`, so an inactive branch stays in the picker | retiring would not hide it; separate package |
| **O-DPICK1-4** | `BR_UPH-003` vs `BR-UPH-003`, and the code is not shown in the picker | disambiguation (Option C) |
| CI | The pushed commit's CI run | unverified until a run completes |
| Full suite | The remaining backend modules | not run in this package; CI covers them |

---

## 11. Status

| Status | Position for this work package |
|---|---|
| **IMPLEMENTED** | yes — `backend/organization/main.py` (one field list, one snapshot helper, before/after ordering) and `backend/organization/tests/test_branch_update_audit.py` exist and are reachable through `PATCH /api/v1/branches/{id}` |
| **TESTED** | yes — 10 focused tests (4 red before the fix), a 306-test regression set, 2,237 collected; commands, exit codes and counts in §6 |
| **VERIFIED** | **partially** — verified by tests that read PostgreSQL directly (a second, independent artefact), but **not** by a browser, a live API call on a deployed service, or CI. That is not called VERIFIED here |
| **DEPLOYED** | **no** — the Ubuntu host still runs `8384ef6` |
| **ACCEPTED** | **no** — acceptance is the Product Owner's decision, not this document's |
