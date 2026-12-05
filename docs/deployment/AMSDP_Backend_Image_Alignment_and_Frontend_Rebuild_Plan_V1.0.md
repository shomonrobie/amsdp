# AMSDP Backend Image Alignment and Frontend Rebuild Plan — V1.0

> **Date:** 2026-12-05
> **Author:** Cline (Windows development workstation, `E:\amsdp`)
> **Status:** **PROPOSED — NOT EXECUTED.** No service has been built, rebuilt, stopped or
> restarted to produce this plan, and none may be until the Product Owner approves an option
> in §8. Nothing here is DEPLOYED or ACCEPTED.
> **Answers:** **O-D1-1** (are the eight older backend images a real problem?) and the defect
> browser verification found (**F-5**, §7), which changes what a rebuild would be *for*.

---

## 1. The finding this plan resolves

The approved P2 deployment range was `656db8e` → `47e7a55`, and the approved **step 8**
authorised rebuilding **only** `scheduling` and `frontend`. That range also carries the P1
work package, which touches `backend/common/`. The eight services that were **not** rebuilt
therefore run a copy of `common/` older than the repository. O-D1-1 asked a precise question:

> Do the eight older backend images have a real compatibility or consistency problem?

**Answer: no — and not as an opinion, but because those services cannot observe the
difference.** §3–§6 show it. The residual problem is a *bill-of-materials* one (§6), and the
one rebuild that P2 genuinely needs is a **frontend** rebuild (§7) for a defect of a
different kind.

---

## 2. The exact change in the deployed range

`git diff 656db8e..47e7a55 -- backend/common/` → **+49 / −0**, purely additive, two files:

| File | Added | What it is |
|---|---|---|
| `backend/common/auth.py` | +32 | `require_any_permission(*resources)` — a dependency factory that raises 403 unless the caller holds **at least one** of the named capabilities. |
| `backend/common/permissions.py` | +17 | One string appended to `PERMISSIONS["receptionist"]`: `"schedule.session.create"` (owner decision **D-1**), with its rationale in comments. |

Nothing was removed, renamed or re-signatured. No table, column, migration, environment
variable or configuration key changed.

---

## 3. Who references the new symbols

Exhaustive, at `47e7a55`:

| Reference | Where | Use |
|---|---|---|
| `require_any_permission` | `backend/scheduling/main.py:14` | import |
| | `backend/scheduling/main.py:194` | the **empty schedule container** route: `require_any_permission("schedule.*", "schedule.session.create")` |
| | `backend/scheduling/sessions.py:36` | import |
| | `backend/scheduling/sessions.py:743`, `:811` | the session create and preview routes: `require_any_permission("schedule.manage", "schedule.session.create")` |
| `schedule.session.create` | `backend/common/permissions.py:119` | the capability itself |
| | the three `scheduling` call sites above | the only readers |
| both | `backend/scheduling/tests/*`, `backend/tests/test_role_coverage.py`, `test_scheduling_front_desk.py`, `test_facility_doctor.py` | tests |

**No file outside `backend/scheduling/` and the test suites names either symbol.**

Reproduce with (read-only):

```powershell
git --no-pager diff 656db8e..47e7a55 -- backend/common/
Get-ChildItem backend -Recurse -Include *.py |
  Select-String -Pattern 'schedule\.session\.create|require_any_permission'
```

---

## 4. Why the eight older images are not in a compatibility problem

1. **Imports resolve inside the image.** An older image's `common/auth.py` simply has no
   `require_any_permission`. That is a missing attribute only for code that imports it, and no
   module outside `scheduling` does. The eight services import `common.auth` for
   `get_current_user`, `require_permission`, `AuthContext` and `require_branch_access` —
   all unchanged in the range.
2. **A capability string is inert unless something checks it.** Adding
   `"schedule.session.create"` to the receptionist list can only change the result of a
   `check("schedule.session.create", …)` call. `appointment`, `queuing`, `organization` and
   `identity` call `check()` / `check_granted()` with **fixed literals that already existed**
   (`queue.manage`, `patient.create`, `schedule.manage`, `platform.admin`, …). None of them
   ever asks about the new string, so none of their decisions can differ.
3. **There is no capability catalogue over HTTP.** No route in `backend/` matches
   `/(permissions|capabilities`; `identity/main.py:179` uses `PERMISSIONS` only to validate
   that a submitted **role name** exists, and `identity/permissions.py` re-exports the dict
   for in-process use. So an older image cannot serve a *stale catalogue* to the browser,
   because no image serves a catalogue at all.
4. **Grants come from the database on every request, not from `identity`.** `common/auth.py`
   `get_current_user` decodes the JWT (role and branch only — lines 375, 420) and then calls
   `_load_capability_grants(session, uid)` (lines 366, 411), which selects from
   `staff_capability_grants`. The **serving** service's own copy of `common/permissions.py` and
   the database therefore decide authorisation. `scheduling` uses its new copy; the others
   would still decide the same way with their old one.
5. **The decision is fail-closed in the other direction too.** Had the range *removed* a
   capability, the eight old images would still hold the old (wider) list — but nothing was
   removed, so this risk does not arise.

**Conclusion.** For the eight unrebuilt services the difference is unobservable: same imports,
same decisions, same audit behaviour, same responses.

---

## 5. What would falsify this analysis

Stated so the owner can test the reasoning rather than trust it:

* Any `common/` change that **removes or re-signatures** a symbol those services import — none
  in this range (`+49 / −0`).
* Any service outside `scheduling` beginning to reference the two new symbols — none at
  `47e7a55` (§3).
* A capability **catalogue endpoint** (`/permissions`, `/capabilities`, `/me` returning a
  capability list served from `PERMISSIONS`) — none exists today (§4.3).
* Capability material **embedded in the JWT** instead of re-read per request — the token
  carries role and branch, and `get_current_user` re-reads grants from the database (§4.4).
  If a future change moves capabilities into the token, this analysis must be redone.
* A schema or configuration key changing in the range and only one side knowing it — no
  migration, no new environment key, database revision unchanged at `d1a4c7e92b38`.

---

## 6. What *is* genuinely inconsistent (and is not behavioural)

An operator on the host can run `git rev-parse HEAD` and read `47e7a55`, while eight images
were built from `656db8e`. That is a **traceability** gap, not a correctness gap:

* `scheduling` `4d8519f11545…` and `frontend` `3875a1abde87…` were built from `47e7a55`.
* The other eight remain at their pre-P2 image IDs, i.e. from `656db8e`.
* The `:pre-p2` rollback tags still exist for the two rebuilt images.

**Mitigation that needs no rebuild:** this plan and the accompanying record state the mapping
image → revision explicitly, so "what is running" is answerable without assuming one revision
describes all ten containers. A cheaper fix at the next authorised build is to stamp
`org.opencontainers.image.revision` / `…title` labels so the mapping is *in* the image rather
than in a document.

---

## 7. The defect that does need a rebuild — F-5 (found by browser verification)

Browser verification of the deployed stack (recorded in
`deployment/AMSDP_Scheduling_P2_Post_Deployment_Remediation_and_Browser_Verification_Record_V1.0.md`)
found that **the Preview button cannot work in the deployed frontend**:

```
POST /api/v1/branches/demo-br-001/sessions/preview  →  404 {"detail":"Not Found"}
```

**Root cause.** `frontend/next.config.js` proxies this API surface by explicit rewrite rules.
Line 13 maps **only the exact path** `/api/v1/branches/:branchId/sessions` to `scheduling:8004`.
`sessions/preview` does not match it, so it falls through to the generic rule at line 22,
`/api/v1/branches/:path*` → `organization:8001`, which has no such route.

Three independent confirmations (read-only):

| Probe | Result | Meaning |
|---|---|---|
| `organization:8001` on that path (from inside the frontend container) | `404 {"detail":"Not Found"}` | the generic rule's target has no such route |
| `scheduling:8004` on the same path | `405 {"detail":"Method Not Allowed"}` | the route **exists** there (GET refused, POST only) |
| `/app/next.config.js` inside the **running** container | lines 13 and 22, no `preview` rule | the image matches the repository; this is a code gap, not a stale build |

**Consequence.** With no preview verdicts, `previewed` stays false, so **Publish stays disabled**
— the P2 UI is fail-closed: it cannot make a bad write, but it also cannot publish anything.
The API itself is correct and was verified directly (200 with per-session verdicts). So P2 is
**DEPLOYED and API-verified, and not usable from the browser.**

**The patch (one rule, not applied — awaiting approval):**

```js
// frontend/next.config.js, immediately after the rule on line 13
{ source: '/api/v1/branches/:branchId/sessions/preview',
  destination: 'http://scheduling:8004/api/v1/branches/:branchId/sessions/preview' },
```

The exact-path rule on line 13 must be **kept**: Next's `:path*` does not match an empty
remainder, so widening it to `sessions/:path*` would break the publish route it already serves.
Ordering matters — the preview rule must precede the generic `/api/v1/branches/:path*` rule.

**Guard test (proposed, not written).** A small Node check that extracts every `'/api/v1/…'`
literal from `frontend/pages` and `frontend/lib`, converts each rewrite `source` to a matcher,
and fails if any call path has no rule. That would have caught F-5 before deployment, and it
runs without a browser or a server. It is new tooling and therefore needs approval on its own.

**Adjacent, in the same rebuild:** `frontend/pages/index.js:37` still advertises the demo
password key as `AMSDP_DEMO_PASSWORD_ADMIN`; the working key is `AMSDP_DEMO_PASSWORD` (O-D1-2).
A one-word text fix that cannot take effect until the frontend is rebuilt anyway.

---

## 8. Options for the Product Owner

### Option A — recommended: frontend-only rebuild

Apply the F-5 rewrite rule (and, if approved, the `index.js` hint correction), then rebuild and
recreate **`frontend` alone**.

| Item | Value |
|---|---|
| Services affected | `frontend` only (1 of 10) |
| Backend images rebuilt | **none** — §4 shows they need no alignment |
| Database action | **none.** No migration, no reset, no seed; `alembic_version` stays `d1a4c7e92b38` |
| Backup implications | **no new backup required** (no schema or data change). The last verified backup stays `amsdp_pre_p2_20261205T063534Z.dump`, 1,895,566 B, SHA-256 `a20e116c…f009bc` |
| Rollback tag | new `frontend:pre-p2-fix` applied **before** the build; `:pre-p2` stays as the P2-era floor |
| Host repository | already at `47e7a55`; the patch commit would be a deliberate, recorded advance of the host to the new SHA (a separate authorised act, like the earlier doc-only sync decision) |
| Verification | `/`, `/schedules`, `/scheduling` 200; **preview through the browser proxy returns 200**; per-row verdicts render (one publishable, two refused); Publish enabled with the publishable count; the stale-preview guard still disables it; **zero** non-preview write requests in the browser log |
| Expected audit delta | **zero** — a preview by `br_admin` on its own branch writes nothing (proved in the P2 record) |
| Downtime | one container recreate, ~30 s |

### Option B — rebuild all nine changed services

| Item | Value |
|---|---|
| Services affected | 9 (all but `audit`) |
| Benefit established | **none** — §4 shows the eight observe no difference |
| Cost | 8 unnecessary builds and recreations, 8 uptime resets, 8 chances to introduce an unrelated regression |
| Verdict | **not recommended** |

### Option C — no rebuild at all

P2 keeps its API-level verification, the P2 UI stays unusable, and the F-5 patch waits for a
later work package. Legitimate if the demo does not need the `/scheduling` screen.

---

## 9. Explicitly out of scope (must not happen under this plan)

* No database migration, reset, seed or restore; no change to `amsdp` or `amsdp_demo`.
* No modification to schedules, appointments, patients or sessions.
* No publish of a session during verification; no Publish/Retry click.
* No change to D-6 coverage on `PATCH /schedules/{id}` — **O-P2-5 stays deferred**.
* No retirement of the rollback tags.
* Nothing marked ACCEPTED.
* No rebuild of the eight backend services unless Option B is chosen explicitly.

---

## 10. Open items

| ID | Item | Owner |
|---|---|---|
| **O-D1-1** | Choose Option A, B or C above. | Product Owner |
| **O-D1-5** | Approve the F-5 rewrite patch (and whether the `index.js` hint fix rides with it). | Product Owner |
| **O-D1-6** | Approve the rewrite-coverage guard test as new tooling. | Product Owner |
| **O-P2-3** | No PostgreSQL-level scheduling concurrency test exists; stays open. | — |
| **R-4** | Backup verified readable, never restored; stays open. | — |

---

## 11. Governance and skill compliance (`.clinerules` §6)

* **Domains (§4 routing):** Docker/deployment → §13 host rules; database schema → read-only,
  no migration; multi-tenant → the capability change was reasoned about but not modified;
  documentation → §11/§12.
* **Documents read in this session:** `docs/product/` was not needed (no business rule changes);
  `backend/common/{auth,permissions,models}.py`, `frontend/next.config.js`,
  `frontend/pages/{index,scheduling}.js`, `frontend/lib/{facility,auth,i18n}.js`, this
  repository's deployment record and the Docs Index revision history.
* **Skills:** none installed (§5). Governance documents and direct code reading were used
  instead; **no skill was pretended.**
* **Evidence standard (§7):** every claim above is either a quoted source line, a reproducible
  read-only command, or a live probe with its output recorded. **No service was built,
  restarted, migrated or written to.**
* **Secrets (§3):** no password, token or key value appears in this document; the live probes
  used no credentials or an in-process environment variable that was never printed.

---

## 12. Where this is recorded

* This plan: `docs/deployment/AMSDP_Backend_Image_Alignment_and_Frontend_Rebuild_Plan_V1.0.md`
* Browser verification and the O-D1-2 correction:
  `docs/deployment/AMSDP_Scheduling_P2_Post_Deployment_Remediation_and_Browser_Verification_Record_V1.0.md`
* The deployment this follows:
  `docs/deployment/AMSDP_Scheduling_P2_Deployment_and_Live_Verification_Record_V1.0.md`
* Work-package register: `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` (§91)
* Document index: `docs/governance/AMSDP_Docs_Index_V1.0.md` (Revision 136)
