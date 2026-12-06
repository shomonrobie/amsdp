# AMSDP — The stray `Uttara Branch`: impact assessment and retirement proposal

> **Task ID:** `AMSDP-PICK-2026-12-04` · **Decision answered:** **D-PICK-1** (Product Owner, 2026-12-04)
> **Date:** 2026-12-05 · **Status:** **INVESTIGATION AND PROPOSAL — nothing changed, nothing executed**
> **Written under:** `.clinerules` §11 (`docs/audit/`) and §6
> **Companion document:** `docs/implementation/AMSDP_Scheduling_Branch_Picker_Hardening_Implementation_Report_V1.0.md` (D-PICK-2/3/4)
> **Diagnosis this follows:** `docs/audit/AMSDP_Scheduling_Doctor_and_Chamber_Picker_Diagnosis_V1.0.md`
> **Authority for the act this document proposes:** an **explicit, separate** Product Owner approval of the exact operation. D-PICK-1 authorises this investigation; it does not authorise the change.

---

## 1. The decision, and what this document does about it

D-PICK-1 says: *"Investigate the empty test-created Uttara branch and all its references, relationships,
audit history and dependencies. Prepare a safe retirement proposal. Prefer marking it inactive/retired
rather than physically deleting it. Investigation and proposal are authorised. Do not retire, deactivate
or modify the branch or its related data until the Product Owner separately approves the exact
operation."*

This document is that investigation and that proposal. **No row was inserted, updated or deleted.** Every
statement below comes from a read-only `SELECT` through `docker compose exec db psql -U amsdp -d amsdp` on
the Ubuntu host (§10).

---

## 2. The branch, measured

| Field | Value |
|---|---|
| `id` | `907face5-2ae0-4e26-9830-81773292ecfb` |
| `name` | **Uttara Branch** |
| `code` | **`BR_UPH-003`** |
| `status` | `active` |
| `organization_id` | `demo-org-001` (the seeded demo organisation, *Uposhak Hospital*) |
| `address` | `Sec 17, Uttara, Dhaka` |
| `phone` | `+880-2-5551235` |
| `config` | `{}` |
| `created_at` | **2026-11-15 09:21:30.336501+00** |

### 2.1 It is a near-duplicate of a real branch, and the near-duplicate is invisible at a glance

The demo seed creates the real Uttara branch. Both rows exist today:

| id | name | code | created | business data |
|---|---|---|---|---|
| `demo-br-003` | Uttara Branch | `BR-UPH-003` | 2026-12-02 18:43:09 | **3** rooms, 2 floors, 2 departments, 2 doctor assignments, 2 schedules, 5 staff, **244** appointments |
| `907face5-…` | Uttara Branch | `BR_UPH-003` | 2026-11-15 09:21:30 | **none of the above — all zero** |

The names are **identical** and the codes differ only in one character: `BR-UPH-003` (seeded) versus
`BR_UPH-003` (stray) — a **hyphen versus an underscore**. In most fonts that difference is invisible, so
the two entries in the scheduling picker read as two branches called "Uttara Branch". The empty one was
created **first**, so in a list ordered by creation it can appear above the real clinic.

### 2.2 Everything else about the six branches in the organisation

| id | name | code | status | created |
|---|---|---|---|---|
| `demo-br-001` | Main Branch | `BR-UPH-001` | active | 2026-11-07 08:53:04 |
| `907face5-…` | **Uttara Branch** | `BR_UPH-003` | active | **2026-11-15 09:21:30** |
| `demo-br-002` | Dhanmondi Branch | `BR-UPH-002` | active | 2026-11-16 04:25:39 |
| `demo-br-hq` | Head Office — Gulshan | `BR-UPH-HQ` | active | 2026-12-02 18:43:09 |
| `demo-br-003` | Uttara Branch | `BR-UPH-003` | active | 2026-12-02 18:43:09 |
| `demo-br-004` | Chattogram Branch | `BR-UPH-004` | active | 2026-12-02 18:43:09 |

`demo-br-002` is dated 2026-11-16, i.e. **also earlier than the seed run** that produced `demo-br-hq`,
`demo-br-003` and `demo-br-004` (2026-12-02). That is not evidence of a defect — the seed is idempotent and
reuses rows it created on an earlier run — but it is the reason a "created before the seed" argument cannot
by itself identify the stray branch, and why §4's audit trail is used instead.

---

## 3. Every reference and relationship, measured

The schema has **16 tables with a `branch_id` column**, all of them foreign keys to `branches`. Each was
counted for this branch:

| Table | Rows for `907face5-…` | Meaning |
|---|---:|---|
| `appointments` | **0** | no appointment was ever booked at it |
| `audit_events` | **6** | six audit rows carry it as their `branch_id` — see §4 |
| `doctor_branches` | **0** | no doctor is assigned to it |
| `facility_departments` | **0** | no department |
| `facility_floors` | **0** | no floor |
| `facility_rooms` | **0** | no chamber — this is why the chamber picker reads `চেম্বার নির্ধারিত নয়` |
| `notifications` | **0** | nothing was ever sent |
| `queue_announcement_deliveries` | **0** | — |
| `queue_displays` | **0** | no display is bound to it |
| `queue_entries` | **0** | no patient was ever queued |
| `schedule_blocks` | **0** | — |
| `schedule_change_requests` | **0** | — |
| `schedule_sessions` | **0** | — |
| `schedules` | **0** | no clinic schedule exists for it |
| `staff_capability_grants` | **0** | no capability grant scopes it |
| `staff_users` | **0** | **no staff member is based there** |

So the branch is a **shell**: a row in `branches` with an address and a phone number, and nothing hanging
off it except audit history. That matches the diagnosis exactly — selecting it produces an empty doctor
picker (0 assignments) and an empty chamber list (0 rooms).

Two further searches found no hidden references:

* no other table in the schema has a column whose name mentions "branch" (`%branch%`) apart from the 16
  above;
* `to_jsonb(audit_events)::text like '%907face5%'` returns **7** rows — the 6 with `branch_id` plus one
  more where the identifier appears inside a payload; §4 lists all seven.

---

## 4. Audit history — the seven rows that mention it

The audit trail is append-only (`.clinerules` §3). These rows exist and will continue to exist whatever is
decided:

| # | When (UTC) | Service | Action | Actor | Branch column | Payload |
|---|---|---|---|---|---|---|
| 1 | 2026-11-15 09:21:30 | `organization` | **`branch.created`** | `98d54aea-…` (role `org_admin`) | the stray branch | `{"code": "BR_UPH-003", "name": "Uttara Branch"}` |
| 2 | 2026-11-30 10:29:18 | `organization` | `platform.cross_org.access` | `57a01311-…` (`super_admin`, user **admin**) | the stray branch | platform capability access, `actor_organization_id: demo-org-001` |
| 3 | 2026-12-04 17:34:39 | `identity` | `session.branch.switched` | `dc7e1fc2-…` (`org_admin`, user **org_admin**) | the stray branch | `{"branch_id": "demo-br-hq"}` → `{"branch_id": "907face5-…"}` |
| 4 | 2026-12-04 17:40:02 | `identity` | `session.branch.switched` | same | the stray branch | `{"branch_id": "demo-br-hq"}` → `{"branch_id": "907face5-…"}` |
| 5 | 2026-12-05 09:36:01 | `organization` | `platform.cross_org.access` | `57a01311-…` (`super_admin`) | the stray branch | platform capability access |
| 6 | 2026-12-05 10:59:21 | `identity` | `session.branch.switched` | `dc7e1fc2-…` (`org_admin`) | the stray branch | `{"branch_id": "demo-br-001"}` → `{"branch_id": "907face5-…"}` |
| 7 | 2026-12-05 11:00:58 | `identity` | `session.branch.switched` | same | **`demo-br-hq`** | `{"branch_id": "907face5-…"}` → `{"branch_id": "demo-br-hq"}` — the switch **away** from it |

### 4.1 What the creation row says, and what it cannot say

Row 1 is the important one. Its `organization_id` is `demo-org-001` and its actor role is `org_admin`, which
is exactly what `POST /api/v1/branches` records for a legitimate creation by an organisation administrator
(`backend/organization/main.py:272-298`, audited as `branch.created`).

Its **actor no longer exists**: `select count(*) from staff_users where id =
'98d54aea-42e3-4332-81a2-506de012531f'` returns **0**. The two live actors in this history are the seeded
`admin` (super administrator) and `org_admin` (organisation administrator), both staffed at `demo-br-hq`;
neither is the creator.

That is consistent with — but does not prove — a **non-demo fixture** having created it: a staff row that a
test or an ad-hoc script created, whose token then called the branch-creation route, and whose staff row was
afterwards removed. `amsdp_test_support.purge_org` never deletes staff users (reference rows are kept
because the audit trail points at them), so the removal came from somewhere else, or the actor was never in
this database at all. **The evidence supports "not created by the demo seed and not attributable to a
current person" without settling the exact mechanism.** The companion report's D-PICK-2 work is what makes
the mechanism unrepeatable.

### 4.2 What the switch rows say about how it was selected

Rows 3, 4 and 6 are `session.branch.switched` with `org_admin` as the actor — the `AppShell` branch
switcher, which is a **server act**: it re-validates the branch against the permitted set and re-issues the
token. The switch is therefore not a browser-side accident; the branch was genuinely reachable and
permitted for that administrator, because it is an `active` branch of their own organisation. Row 7 records
the switch back to Head Office at 2026-12-05 11:00:58, which is why a fresh login now lands on
`demo-br-hq`.

---

## 5. Dependencies that constrain the options

### 5.1 A physical delete is blocked by the audit trail, and that is a feature

All 16 foreign keys to `branches` are `ON DELETE NO ACTION`:

```
appointments_branch_id_fkey              NO ACTION
fk_audit_events_branch                   NO ACTION
doctor_branches_branch_id_fkey           NO ACTION
facility_departments_branch_id_fkey      NO ACTION
facility_floors_branch_id_fkey           NO ACTION
facility_rooms_branch_id_fkey            NO ACTION
notifications_branch_id_fkey             NO ACTION
queue_announcement_deliveries_…_fkey     NO ACTION
queue_displays_branch_id_fkey            NO ACTION
queue_entries_branch_id_fkey             NO ACTION
schedule_blocks_branch_id_fkey           NO ACTION
schedule_change_requests_branch_id_fkey  NO ACTION
schedule_sessions_branch_id_fkey         NO ACTION
schedules_branch_id_fkey                 NO ACTION
staff_capability_grants_branch_id_fkey   NO ACTION
staff_users_branch_id_fkey               NO ACTION
```

Fifteen of those tables are empty for this branch, so they impose nothing. **`audit_events` is not**, and it
cannot be: the only way to delete the branch row would be to delete or anonymise the seven audit rows first,
which `.clinerules` §3 forbids outright ("Audit events are append-only and persistent; never delete,
truncate, or rewrite the audit trail"). A physical delete is therefore not a *risky* option — it is an
**illegal** one under the project's own rules, unless the audit rows are falsified first.

### 5.2 Retiring it does not, by itself, remove it from the picker

`GET /api/v1/orgs/{org_id}/branches` (`backend/organization/main.py:301-313`) returns every branch of the
organisation **without filtering on `status`**, and `frontend/pages/scheduling.js` renders whatever that list
returns. So setting `status = 'inactive'` will:

* make the branch unusable for **new** work in the paths that check status, and
* leave it **visible** in the scheduling branch picker until either the API filters it or the page does.

Whatever the Product Owner decides, the "two Uttara Branches" confusion does not disappear by itself. Two
follow-ups are therefore part of the proposal, not optional extras: annotate or filter inactive branches in
the picker (O-DPICK1-3), and consider whether an inactive branch should be offered for *new* scheduling at
all (it should not).

### 5.3 The retirement operation exists, is authorised, and is audited — with one defect

`PATCH /api/v1/branches/{branch_id}` accepts `name`, `address`, `phone` and `status`
(`backend/organization/main.py:332-358`), requires the `branch.manage` capability, checks organisation
access with `require_org_access`, and writes a `branch.updated` audit event. Retiring is a **supported,
permissioned, audited** operation — no schema change, no migration, no ad-hoc SQL.

**Recorded defect (O-DPICK1-1).** In that handler the audit row is built *after* the fields are assigned
(lines 343-351), so `before` and `after` both report the **post-change** values. A retirement performed today
would produce an audit event that does not show the previous `status`. That is an audit-fidelity bug in a
project whose non-negotiables include a truthful, append-only trail. It is **not fixed here** — it is a
separate work package (a two-line fix plus its test), and it should be fixed **before** the retirement is
performed, otherwise the one audit row the retirement produces will be partly untrue.
**Update 2026-12-05: fixed and tested** in `eb6a6de` — see §12.

---

## 6. Options

### A. Do nothing (baseline)

Keep the branch `active` and rely on the new empty-state message and on operator care.

* No database act. No risk.
* Leaves a duplicate that looks identical to the real clinic in every picker, permanently, and leaves
  `session.branch.switched` able to land an administrator on a branch with no doctors again.
* Cheap, and honest only if the Product Owner accepts the permanent ambiguity.

### B. Retire it — `status: 'active' → 'inactive'` (recommended)

One `PATCH /api/v1/branches/907face5-2ae0-4e26-9830-81773292ecfb` with `{"status": "inactive"}`, performed by
an account holding `branch.manage` (`admin` or `org_admin`), after the audit-fidelity defect above is fixed.

* Nothing is deleted; the seven audit rows keep resolving; every foreign key stays satisfied.
* The branch stops being a plausible operating target, and the state is visible in the data.
* Reversible by a second `PATCH` — the branch row is never lost.
* Does **not** remove it from the picker until O-DPICK1-3 is done (§5.2).
* Requires: approval of this exact call, a pre/post read-back, and the audit fix first.

### C. Retire **and** disambiguate

Option B plus the two follow-ups: the branches list (or the page) marks `inactive` branches and does not
offer them for new scheduling, and the duplicate name becomes distinguishable (e.g. the code is shown in the
option label — which also exposes the `BR-UPH-003` / `BR_UPH-003` difference that is invisible today).

* The only option that removes the *confusion*, not just the shell.
* Larger: touches `backend/organization/main.py` and `frontend/pages/scheduling.js`, so it needs its own work
  package and a deployment.

### D. Delete the branch row (rejected)

Blocked by the append-only audit trail (§5.1). Would require deleting or rewriting seven audit rows — a
`.clinerules` §3 violation — and would leave `audit_events.target_id` dangling for any future reader.
**Not proposed.**

---

## 7. Recommendation

1. **Fix the `branch.updated` audit defect first** (O-DPICK1-1): two lines and a test, so the retirement's
   own audit row tells the truth. — **Done 2026-12-05 (`eb6a6de`), see §12.**
2. **Retire the branch (Option B)** with one approved `PATCH … {"status": "inactive"}`, by a permitted
   administrator, with a read-back of the branch row before and after and the resulting `branch.updated`
   audit row quoted in the execution record.
3. **Then disambiguate (Option C's follow-ups)** as a separate package: do not offer inactive branches for new
   scheduling, and make the two "Uttara Branch" entries distinguishable by code.
4. **Leave the audit trail exactly as it is.** It is the evidence that this branch was a shell, and the only
   record of who switched into it.

---

## 8. What was not done

* No `UPDATE`, `INSERT`, `DELETE`, `TRUNCATE` or DDL was issued, on any table, in any database.
* The branch's `status`, `name`, `code`, `address` and `phone` are **unchanged**; it is still `active`.
* No code was changed for this decision; the `PATCH` handler defect is reported, not fixed.
* No deployment, no service restart, no migration, no backup, no restore.
* Nothing is **ACCEPTED**. The proposal above is a request for approval, not an execution record.

---

## 9. Open items

| ID | Item | Consequences |
|---|---|---|
| **O-DPICK1-1** | `PATCH /api/v1/branches/{id}` builds its audit `before` **after** mutating the row, so a status change records identical before/after | an honest retirement audit row — fix before the retirement |
| **O-DPICK1-2** | The creator of the branch (`98d54aea-…`) is not in `staff_users`; the exact creation path cannot be reconstructed from the database alone | nothing (D-PICK-2 removes the repeatability); stated so nobody claims a provenance that is not proven |
| **O-DPICK1-3** | The branches list does not filter `status`, so an inactive branch stays in the scheduling picker | the benefit of retiring; needs its own work package |
| **O-DPICK1-4** | The stray branch's code is `BR_UPH-003` and the real one's `BR-UPH-003`; a code is not shown in the picker, so the difference cannot be seen | disambiguation (Option C) |

---

## 10. How the evidence was obtained

Read-only, from the Ubuntu host `192.168.68.108`, over the SSH access recorded in `.clinerules` §13.3, with
`docker compose exec -T db psql -U amsdp -d amsdp` and the SQL passed on **stdin from a file** (the
`docker compose exec` stdin-consumption trap the diagnosis recorded). Every statement was a `SELECT` against
`information_schema`, `pg_constraint`, `branches`, `staff_users`, `audit_events`, or a per-table `count(*)`
built with `query_to_xml`. No password was read into a report, printed or passed as an argument; the
connection used the container's own role, and nothing here quotes a credential.

| Claim | Grade |
|---|---|
| The branch exists, is `active`, is a near-duplicate of `demo-br-003`, and has zero business rows | **VERIFIED** (SQL, counts quoted) |
| Seven audit rows mention it, including `branch.created` and four `session.branch.switched` | **VERIFIED** (SQL, rows quoted) |
| The creating actor is absent from `staff_users` | **VERIFIED** (SQL, `count(*) = 0`) |
| All 16 foreign keys to `branches` are `NO ACTION` | **VERIFIED** (SQL, `pg_constraint`) |
| A delete would therefore be blocked by `audit_events` | **DERIVED** from the two verified facts above — not attempted |
| `PATCH /api/v1/branches/{id}` records post-change `before` values | **VERIFIED by reading the handler** (`backend/organization/main.py:343-351`); not exercised |
| The branches list does not filter on `status` | **VERIFIED by reading the handler** (`:301-313`) |
| The branch was created by a test fixture | **NOT PROVEN** — consistent with the evidence, explicitly not claimed as fact (§4.1) |

**Re-measured after publication (follow-up commit).** Every figure above was measured again, read-only, from the
same host in the session that published this assessment — after the code in `4cf7e11` was committed — and the
numbers are unchanged:

| Re-check | Result |
|---|---|
| Branch row | `Uttara Branch` · code `BR_UPH-003` · `status = active` |
| Public tables carrying `branch_id` | **16**; non-zero for this branch: **`audit_events` = 6** only, every other table `0` |
| Audit rows mentioning the id | **7** — `branch.created` (1), `platform.cross_org.access` (2), `session.branch.switched` (4) |
| Foreign keys to `branches` | **16**, all `confdeltype = 'a'` (`NO ACTION`) |
| Creating actor `98d54aea-42e3-4332-81a2-506de012531f` in `staff_users` | **0 rows** |

The table enumeration was rebuilt from `pg_class` + `pg_attribute` on this pass (the first pass enumerated
`information_schema.columns`), so the 16-table list is confirmed by a second, independent catalogue read rather
than by repeating the same query.

---

## 11. Governance compliance (`.clinerules` §6)

| Item | Application |
|---|---|
| §1 precedence | Owner decision D-PICK-1 governs; `.clinerules` §3 (audit trail) constrains the options; nothing overrides either. |
| §3 non-negotiables | No audit row touched; no secret read into this document, printed or quoted; no client-side authorisation introduced. |
| §5 skills | No skill package installed; governance documents used; no skill claimed. |
| §7 evidence | Every count quoted was measured; the one inference (§4.1) is labelled as inference. |
| §11 output location | `docs/audit/`, the folder for investigations and findings; collision-checked; no document moved, renamed or deleted. |
| §12 reading | Docs Index read first; the diagnosis report read in this session and cited; source files read rather than remembered. |
| §13.5 database safety | Read-only. No create/migrate/seed/reset/drop. The stricter rule for destructive acts governs the proposal: it is an approval request, not an action. |

---

---

## 12. Amendment A-1 (2026-12-05) — O-DPICK1-1 is fixed; the retirement is still not performed

This section is **appended**, not substituted: everything above stands as written on 2026-12-05 for the
investigation commit `4cf7e11`. One of its findings has since been corrected in code, so it is recorded here
rather than silently edited above.

**What changed.** O-DPICK1-1 — the `branch.updated` event built `before` *after* mutating the row, so both halves
of the record carried the post-change values — is **fixed and tested**, in commit
**`eb6a6de1dedc924e81a000f8aa1fa585e4fcbdf0`** (2 files, +353/−3):

* `backend/organization/main.py` — `before = _branch_snapshot(branch)` is taken from the persisted row before the
  `setattr` loop, `session.flush()`, then `after=_branch_snapshot(branch)`; both read the same
  `_BRANCH_AUDITED_FIELDS = ("name", "address", "phone", "status")` the update loop uses.
* `backend/organization/tests/test_branch_update_audit.py` — new, 10 tests, 4 of which failed against the
  unmodified handler and pass now. The oracle reads the four fields from PostgreSQL before and after the
  request, so it proves *when* the snapshot was taken rather than merely that two dictionaries differ.
* Evidence and full detail: `docs/implementation/AMSDP_Branch_Update_Audit_Snapshot_Implementation_Report_V1.0.md`;
  the work-package record is register §94.

**What that means for this assessment.** The §7 ordering still holds — *fix first, then retire* — and the fix is
now the done half. A retirement performed today would produce a `branch.updated` row whose `before` reads
`{"status": "active", …}` and whose `after` reads `{"status": "inactive", …}`, which is the evidence §7 step 2
asks the execution record to quote. The retirement itself is **still a proposal**: no `PATCH` was issued, no
branch was modified, and `907face5-2ae0-4e26-9830-81773292ecfb` is still `active`.

**One correction to the open items in §9**, recorded rather than overwritten:

| ID | Status now |
|---|---|
| **O-DPICK1-1** | **FIXED** — `eb6a6de`, 10 tests, 306-test regression set green (§12 above) |
| **O-DPICK1-1b** | **NEW** — `update_org` (`PATCH /api/v1/orgs/{id}`, `organization.updated`) has the *same* defect: `before` is built after its own `setattr` loop, so an organisation update's audit row also claims the change had already happened. Not fixed: a different audit contract, outside the O-DPICK1-1 package |
| O-DPICK1-2, O-DPICK1-3, O-DPICK1-4 | unchanged — still open, as recorded in §9 |

**Still true, unchanged by the fix:** the retirement needs the Product Owner's explicit approval of the exact
`PATCH`; nothing is deployed (the Ubuntu host remains at `8384ef6`); no database write was performed by this work
package beyond the dedicated test database; and nothing in this assessment is **ACCEPTED**.

*End of assessment. The retirement is not approved, not scheduled and not performed; it awaits an explicit
Product Owner approval of the exact `PATCH` in §6 Option B — with the audit row it will produce now truthful
(§12).*


## 12. Amendment A-2 (2026-12-06) — O-DPICK1-1b is fixed; nothing in this assessment changes

Appended after A-1, and like it **appended rather than substituted**: §1–§11 and Amendment A-1 stand exactly as
written. This amendment records the closure of the open item A-1 raised, and nothing else.

**What changed.** **O-DPICK1-1b** — `update_org` (`PATCH /api/v1/orgs/{org_id}`) built its `organization.updated`
`before` snapshot *after* mutating the row, so both halves of every such event carried the post-change values, and
the payload named only `name` and `status` out of the endpoint's five mutable fields — is **fixed and tested**, in
a work package of its own (register §95; Docs Index Revision 141):

* `backend/organization/main.py` — `before = _org_snapshot(org)` is taken from the persisted row before the
  `setattr` loop, `session.flush()`, then `after=_org_snapshot(org)`; both read the same
  `_ORG_AUDITED_FIELDS = ("name", "address", "timezone", "locale", "status")` the update loop uses.
* `backend/organization/tests/test_org_update_audit.py` — new, 10 tests, 4 of which failed against the unmodified
  handler and pass now. The oracle reads the five fields from PostgreSQL before and after the request, so it
  proves *when* the snapshot was taken rather than merely that two dictionaries differ.
* Evidence and full detail: `docs/implementation/AMSDP_Organization_Update_Audit_Snapshot_Implementation_Report_V1.0.md`.

**The open-items table in A-1, corrected again rather than rewritten:**

| ID | Status now |
|---|---|
| **O-DPICK1-1** | **FIXED** — `eb6a6de`, register §94, Revision 140. **Unchanged by this package** and not re-opened |
| **O-DPICK1-1b** | **FIXED** — register §95, Revision 141, its own 10-test module. Closed here; it was never part of O-DPICK1-1 |
| O-DPICK1-2, O-DPICK1-3, O-DPICK1-4 | unchanged — still open, as recorded in §9 |

**Why this assessment is unaffected.** It is an assessment of retiring one stray branch
(`907face5-2ae0-4e26-9830-81773292ecfb`), and every audit row that retirement will produce is a `branch.updated`
event — the contract O-DPICK1-1 repaired, not the one this package repaired. The §7 ordering (*fix first, then
retire*) is satisfied as it was after A-1, and the retirement's audit row is now truthful on both counts.

**Still true, unchanged:** the retirement needs the Product Owner's explicit approval of the exact `PATCH`; that
branch is still `active` and was not modified; nothing is deployed (the Ubuntu host still runs `8384ef6`); no
database write was performed beyond the dedicated test database; and nothing in this assessment is **ACCEPTED**.

