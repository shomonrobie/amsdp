# AMSDP — `WPA-1` Route and Capability Inventory, and Completion Report

**Document ID:** `AMSDP_WPA-1_Route_and_Capability_Inventory_and_Completion_Report_V1.0`
**Version:** 1.0
**Date:** 2026-12-11
**Work package:** **`WPA-1` — API Route and Capability Inventory (read-only)**
**Authorisation:** `AMSDP-PO-APPROVAL-WPA1-01`; decision record
`docs/decisions/AMSDP_POB-28_Q-P_Resolution_and_Architecture_V1.3.3_Approval_Decision_Record_V1.0.md` §C
**Author:** Cline (agent), on the Windows development workstation
**Repository state used:** working tree at `E:\amsdp`, branch `hackathon-mvp`, read statically; the live probe read the
running development services on the Ubuntu host `192.168.68.108` (`.clinerules` §13.1)
**Evidence level:** **`INSPECTED`** for every row (static source, cited `path:line`) · **`VERIFIED`** for the totals
(two independent artefacts agree: static scan **and** live `openapi.json`) · **`NOT TESTED`** — no behaviour test was
run, and none could be: `WPA-1` changes nothing.
**Implementation status:** **`WPA-1` COMPLETE (read-only)** — no application code, frontend file, schema, data,
migration or seed was modified.

---

## §A — What this work package is, and what it deliberately is not

`WPA-1` is the **measurement** that `VS-01` requires before any authorization change can be justified: a complete,
per-route inventory of the AMSDP API surface with, for each route, what it reads or writes, which capability decides it,
where its tenant context comes from, and whether an authorization decision is missing, duplicated or inconsistent.

**It is read-only by instruction.** The Product Owner's authorisation forbids, during `WPA-1`, any modification of
application code, frontend files, database schema, data, migrations or seeds, and forbids beginning behaviour-changing
implementation. **Nothing in this document is a proposed fix.** Where a defect is found it is *recorded*, with its
`path:line`, and handed to a later package.

**The honest limits of this inventory:**

1. It measures **authorization coverage at the route boundary** — what the route declares and what its handler body
   enforces at entry. It does not prove that a handler's *subsequent* filters are correct for every query; where the
   existing tests cover one of those, this document says so and does not repeat the claim.
2. It is **static-first**. Only the totals are corroborated by a live artefact; the per-route capability mapping is a
   source reading, and a decorator that changes without this document being re-run makes it stale.
3. It covers the **eight running services** plus `backend/app`, i.e. the HTTP surface. It does not inventory the
   frontend, the audit writer, the denial-audit middleware or the database grants; those are separate surfaces.
4. **It does not close `GATE-TESTDB` or `GATE-PROTECTED-FE`.** Neither gate is about routes.

---

## §B — Method, and the codes the tables use

### B.1 How the route set was obtained

| Step | Act | Tool | Result |
|---|---|---|---|
| 1 | Enumerate every HTTP decorator in `backend/` production modules (`@app`, `@router`, `@branch_router`, `@platform_router` × `get/post/put/patch/delete`) | static scan of `.py`, excluding `backend/tests/` and `backend/common/` | **171 route definitions** |
| 2 | For each route, capture the first authorization token within 16 lines of the decorator: `require_permission("…")`, `require_any_permission(…)`, or `Depends(get_current_user)` | same scan | 119 capability-declared, 39 authenticated-only, 11 neither |
| 3 | Resolve router prefixes (`APIRouter(prefix=…)`) so each row shows the **mounted** path | static scan of router constructors | every prefix resolved, including the two-line `branch_router` prefix |
| 4 | Corroborate the totals against the **running system** | read-only `GET /openapi.json` on ports 8110–8117 of `192.168.68.108` | **168 operations / 123 paths** |
| 5 | Reconcile | see §B.4 | **exact agreement** |

**Two artefacts are the right number.** The static scan can see routes the runtime hides (`/health`, `/health/ready`
are `include_in_schema=False`); the runtime proves a route is *actually mounted* and reachable. Neither alone suffices.

### B.2 The scan script (reproducible)

```powershell
# read-only; writes nothing into the application tree
$files = Get-ChildItem backend -Recurse -Include *.py |
         Where-Object { $_.FullName -notmatch '\\tests\\' -and $_.FullName -notmatch '\\common\\' }
foreach ($f in $files) {
  $c = Get-Content $f.FullName
  for ($i=0; $i -lt $c.Count; $i++) {
    if ($c[$i] -match '@(app|router|branch_router|platform_router)\.(get|post|put|patch|delete)\(\s*"([^"]*)"') {
      $m=$matches[2].ToUpper(); $p=$matches[3]; $ln=$i+1; $auth='NONE'; $cap='-'
      for ($j=$i+1; $j -lt [Math]::Min($i+16,$c.Count); $j++) {
        if ($c[$j] -match 'require_permission\(\s*"([^"]+)"') { $cap=$matches[1]; $auth='cap'; break }
        if ($c[$j] -match 'require_any_permission\(')        { $cap='ANY';      $auth='cap'; break }
        if ($c[$j] -match 'get_current_user')                { $auth='auth';    break }
        if ($c[$j] -match '^@') { break }
      }
      "$($f.FullName)|$ln|$m|$p|$auth|$cap"
    }
  }
}
```

**Known limitation of the script, closed by hand.** Five routes pass the capability as a **module constant** on a
continuation line, so the 16-line window saw `NONE` where the source declares it. All five were read and are counted as
**route-declared** (`C`): `organization/announcement_config.py:474` (`PACK_SELECTION_CAPABILITY` = `queue.view`, line 478)
and `scheduling/requests.py:283/483/577/617` (`REQUEST_CAPABILITY` = `schedule.request`, `REVIEW_CAPABILITY` =
`schedule.approve`, lines 75/79). Every remaining "none" below was verified line by line, not inferred.

### B.3 The codes

**Class.**

| Code | Meaning |
|---|---|
| `C` | a capability is **declared on the route** (`Depends(require_permission(...))` / `require_any_permission(...)`), including the five routes that pass it as a module constant |
| `C*` | a capability is **decided inside the handler body** via `check_granted(...)` after `get_current_user`, so a refusal is recorded (audited) — same authority, later decision point, deliberate where the domain needs `*.denied` audit rows |
| `S` | authenticated, **no capability by design**: the route answers about the caller's own token, permissions or branches |
| `P` | **public** — no authentication; the table states what protects it instead |
| `A-DOC` | authenticated, **no capability anywhere**, and the absence is a documented intent (directory read, operational policy read) |
| `A!` | authenticated, **no capability anywhere**, and that is a **deficiency** — the capability matrix already has one, or the route is a write, or it aggregates tenant data with no capability defined at all |
| `PLAT` | the route belongs to the **platform plane** (`platform.*` capability), not the tenant plane |
| `DEF` | platform-plane route whose declared gate is a capability **no seeded role holds**. **No route in this inventory is `DEF`** — the class is defined and unused; `platform.admin` is held by `super_admin` (`permissions.py:40`), see `F-1` |

**Read/write.** `R` returns data; `W` creates, changes or deletes; `R/W` both in one operation (a write that returns a
derived payload). Nothing here distinguishes a tenant-data write from an audit-row write — every `W` also writes audit
rows by design.

**Tenant source** — where the tenant identity comes from. This is the column `VS-01` exists for.

| Code | Source | Enforcement |
|---|---|---|
| `TO` | token: `auth.organization_id` | every query filtered on it |
| `TB` | token branch: `auth.branch_id` + `branch_accessible()` | mis-match → 404 |
| `PO` | path `{org_id}` | `require_org_access()` / `_scoped_org()` → foreign org is **404** |
| `PB` | path `{branch_id}` | `require_branch_access()` / `_scoped_branch()` → foreign branch is **404** |
| `QB` | query `branch_id` | `scoped_branch_id()` / `_scoped_branch()` → **404** |
| `BO` | **body** `organization_id` | validated against the token before use (finding `F-6`) |
| `TK` | tracking token | self-describing: carries the appointment it was issued for |
| `SR` | self-record | the caller's own token / permissions / branch list |
| `—` | no tenant data returned | public registry, platform registry, credential verification |

### B.4 Reconciliation of the totals

| Artefact | Count | Composition |
|---|---|---|
| Static scan, `backend/` production | **171** | 169 decorated routes outside `backend/common/` + 2 health probes in `backend/common/health.py` |
| Live `openapi.json`, eight services | **168** | identity 12, organization 63, patient 4, doctor 20, scheduling 22, appointment 28, queuing 17, audit 2 |
| Difference | **3** | the 2 health probes (`include_in_schema=False`) + `backend/app`'s `GET /` (an aggregator entry point, not a mounted service) |

**171 − 168 = 3, and each of the 3 is named.** No route is unaccounted for; no route appears in the runtime that the
static scan missed. The *totals* are `VERIFIED` precisely because two independent artefacts agree.

**One further definition is deliberately outside both counts, and it is an honest omission rather than a gap.**
`backend/queuing/display.py:556` registers `@router.api_route("/{org_code}/{branch_code}", methods=["POST","PUT","PATCH",
"DELETE"], include_in_schema=False)` — a public display URL that answers every state-changing verb with the same
`405 + Allow: GET` refusal instead of a framework default. It is a real, registered route and it is **not** one of the
171: the scan in §B.2 matches `@router.get/post/put/patch/delete(` and this is `@router.api_route(` with a `methods=[…]`
list. It is named here rather than counted, because inflating the denominator to 172 to include a method-guard shim
would misstate the surface. A reader who re-runs the scan gets 171; a reader who adds this one gets 172 and should know
why this document says 171.




### B.5 — The classification, counted

| Class | Count | Where |
|---|---|---|
| `C` (capability declared on the route) | **124** | 119 literal decorators + the 5 module-constant routes (`announcement_config.py:474`; `requests.py:283/483/577/617`) |
| `C*` (capability decided in the handler body) | **9** | `worklist.py:406` (`patient.read` **and** `appointment.read`); `queuing/main.py:645` (`queue.consult` / `queue.manage`); `announcements.py:201` and `:279` (`ANNOUNCE_CAPABILITIES`); `displays.py:347`, `:370`, `:419` (`queue.display.manage`); `priority.py:432` (`queue.reorder`); `slip.py:378` (`SLIP_CAPABILITIES` via `may_print_slip`) |
| `S` (self-scope, no capability by design) | **4** | `identity/main.py:307` (re-issue own token for another branch), `:326` (`check-permission` introspection), `:384` (`validate`), `organization/main.py:448` (`/me/branches`) |
| `P` (public) | **7** | `backend/app` `GET /`; `identity:262` login; `tracking:268`, `:321` (PQT token); `display.py:386` (org+branch code); `health:2` |
| `A-DOC` (authenticated, no capability, documented) | **7** | `doctor:142`, `:214`; `profile:543`, `:603`, `:760`; `doctor_name_announcement:261`, `:360` |
| `A!` (authenticated, no capability, **deficient**) | **20** | enumerated in §F.2 |
| **Total** | **171** | `124 + 9 + 4 + 7 + 7 + 20 = 171` ✔ |

**All 171 rows are classified and the arithmetic closes.** The `C`+`C*` total of **133** is the number of routes where a
capability actually decides the request. **27** routes — `A-DOC` 7 + `A!` 20 — reach and act on tenant data with **no
capability decision at all**, i.e. **15.8 %** of the surface. That pair of figures is the answer to the `VS-01`
question; `133 / 27 / 20` is the summary line a reviewer should remember, and §F.2 is the list they should read.

**Why `C*` is not a defect.** Deciding a capability one line into the body instead of in the signature deliberately
buys an auditable denial: `displays.py`, `priority.py` and `announcements.py` all write a `*.denied` audit row naming
actor, capability and org/branch before raising 403, which a `Depends()` refusal cannot do as precisely. Those nine
routes are counted as **capability-covered**, and their refusal path is stronger than a decorator's — not weaker.

## §C — The inventory

One row per route definition. `Source` is the `file:line` of the **decorator** in the working tree at the date above, so
a reader can re-check any row in one jump. Paths are **mounted** paths, after the router prefix.

### C.1 `identity` — 12 routes (live: 12 ✓)

| # | Method · mounted path | Source | R/W | Deciding capability | Tenant | Class |
|---|---|---|---|---|---|---|
| 1 | `POST /api/v1/staff/login` | `identity/main.py:262` | W *(issues a token; audited)* | none — credential verification | — | `P` |
| 2 | `POST /api/v1/staff/session/branch` | `identity/main.py:307` | W *(re-issues the caller's own token)* | none by design — the caller may only narrow **their own** token to a branch they can access | `SR` | `S` |
| 3 | `GET /api/v1/staff/validate` | `identity/main.py:384` | R | none — Bearer parsed in-handler; answers about the presented token only | `SR` | `S` |
| 4 | `POST /api/v1/staff/users` | `identity/main.py:172` | W | `staff.manage` | `BO`→validated | `C` |
| 5 | `GET /api/v1/staff/users` | `identity/routes.py:81` | R | `staff.read` | `TO` | `C` |
| 6 | **`GET /api/v1/staff/users/{user_id}`** | `identity/routes.py:99` | **R** | **none** | `TO` | **`A!`** |
| 7 | `PATCH /api/v1/staff/users/{user_id}` | `identity/routes.py:124` | W | `staff.manage` | `TO` | `C` |
| 8 | `POST /api/v1/staff/check-permission` | `identity/routes.py:326` | R | none — introspection of the **caller's** grants | `SR` | `S` |
| 9 | `GET /api/v1/staff/capabilities` | `identity/routes.py:394` | R | `staff.read` | `—` | `C` |
| 10 | `GET /api/v1/staff/users/{user_id}/capabilities` | `identity/routes.py:410` | R | `staff.read` | `TO` | `C` |
| 11 | `POST /api/v1/staff/users/{user_id}/capabilities` | `identity/routes.py:433` | W | `staff.manage` | `TO` | `C` |
| 12 | `DELETE /api/v1/staff/users/{user_id}/capabilities/{capability}` | `identity/routes.py:499` | W | `staff.manage` | `TO` | `C` |

Subtotals: `C` 7 · `S` 3 · `P` 1 · `A!` 1 = 12.

**Row 6 is the sharpest finding in the service.** `GET /staff/users/{user_id}` is the **only** route in `identity` that
reads a single staff record and declares nothing, while its siblings — list (`staff.read`), patch, grant, revoke
(`staff.manage`) — all declare. The query is org-scoped, so it is *not* a cross-tenant leak; it is a **read of another
user's record with no capability decision at all** (finding `F-2.1`).

### C.2 `organization` — 63 routes (live: 63 ✓)

#### C.2.1 Platform-plane configuration (`platform.*`) — 9 routes

| # | Method · mounted path | Source | R/W | Deciding capability | Tenant | Class |
|---|---|---|---|---|---|---|
| 13 | `GET /api/v1/platform/announcement-config` | `announcement_config.py:218` | R | `platform.admin` | `—` | `C·PLAT` |
| 14 | `PUT /api/v1/platform/announcement-config` | `announcement_config.py:240` | W | `platform.admin` | `—` | `C·PLAT` |
| 15 | `GET /api/v1/platform/doctor-name-announcement-config` | `doctor_name_announcement.py:482` | R | `platform.admin` | `—` | `C·PLAT` |
| 16 | `PUT /api/v1/platform/doctor-name-announcement-config` | `doctor_name_announcement.py:499` | W | `platform.admin` | `—` | `C·PLAT` |
| 17 | `POST /api/v1/voice-packs/{pack_id}/approve` | `voice_packs.py:699` | W | `platform.admin` | `—` | `C·PLAT` |
| 18 | `POST /api/v1/voice-packs/{pack_id}/reject` | `voice_packs.py:712` | W | `platform.admin` | `—` | `C·PLAT` |
| 19 | `POST /api/v1/voice-packs/{pack_id}/publish` | `voice_packs.py:720` | W | `platform.admin` | `—` | `C·PLAT` |
| 20 | `POST /api/v1/voice-packs/{pack_id}/retire` | `voice_packs.py:727` | W | `platform.admin` | `—` | `C·PLAT` |
| 21 | `POST /api/v1/voice-packs/{pack_id}/availability` | `voice_packs.py:738` | W | `platform.admin` | `—` | `C·PLAT` |

**Nine routes, one gate, no exceptions.** The platform plane is uniformly gated by `platform.admin`, which is held by
**exactly one role** — `super_admin`, through `*PLATFORM_CAPABILITIES` at `permissions.py:40` (the capability is defined
at line 32 inside `PLATFORM_CAPABILITIES`, whose comment reserves it: "No other role may hold these"). The separate
`platform_support` role holds only `platform.cross_org` and `audit.read`, so support staff can read across tenants but
cannot approve, publish or retire a voice pack. **This plane is correct, and it is the reason `F-1` is not about
`platform.admin`:**

- **`POST /api/v1/orgs` (row 22) does not belong here, and it is the finding.** It is gated on `org.create`, and
  `org.create` is held by **`org_admin` as well as `super_admin`** (`permissions.py:54`, line 42). The handler
  (`organization/main.py:232`) builds an `Organization` straight from the request body with no `require_org_access` and
  no super-admin guard, because a *new* organization has no prior tenant to check against. The consequence is that the
  lowest-privileged *tenant* role that holds `org.create` can provision a new organization — see `F-1`, which is the one
  place where a capability in the matrix grants more than its name implies.
- **The platform plane is defined three times, and only one definition decides anything (`F-1.2`).**
  1. `permissions.py:30–35` `PLATFORM_CAPABILITIES` = `("platform.admin", "platform.cross_org")`, held by `super_admin`
     (line 40) — **the definition that actually works**, because `check()` (line 241) reads `PERMISSIONS`.
  2. `permissions.py:183–201` `PLATFORM_ROLES` declares `platform_admin`, `platform_ops` and `platform_support` with
     capabilities — but `check()` never reads this dict, so those lists authorize nothing. The dict is imported at
     `voice_pack_policy.py:6` and immediately shadowed by that module's own tuple at line 67.
  3. `voice_pack_policy.py:67` `PLATFORM_ROLES = ("super_admin",)` — the membership test the voice-pack and
     announcement-config routes actually use (`announcement_config.py:319, 342`; `voice_packs.py:345`).
  The three agree on `super_admin` and disagree on whether `platform_admin` exists, so today's behaviour is consistent
  **by coincidence of agreement, not by construction**. That is `F-1.2`; nothing here is changed by this report.




#### C.2.2 Organizations and branches — 9 routes

| # | Method · mounted path | Source | R/W | Deciding capability | Tenant | Class |
|---|---|---|---|---|---|---|
| 22 | `POST /api/v1/orgs` | `main.py:232` | W | `org.create` — held by `org_admin` **and** `super_admin` (`F-1`) | `BO`, no prior tenant exists | `C` |
| 23 | `GET /api/v1/orgs` | `main.py:256` | R | `org.read` | `TO` | `C` |
| 24 | `GET /api/v1/orgs/{org_id}` | `main.py:270` | R | `org.read` | `PO` | `C` |
| 25 | `PATCH /api/v1/orgs/{org_id}` | `main.py:286` | W | `org.manage` | `PO` | `C` |
| 26 | `POST /api/v1/branches` | `main.py:326` | W | `branch.manage` | `BO` → validated | `C` |
| 27 | **`GET /api/v1/orgs/{org_id}/branches`** | `main.py:355` | **R** | **none** | `PO` | **`A!`** |
| 28 | **`GET /api/v1/branches/{branch_id}`** | `main.py:392` | **R** | **none** | `PB` | **`A!`** |
| 29 | `PATCH /api/v1/branches/{branch_id}` | `main.py:408` | W | `branch.manage` | `PB` | `C` |
| 30 | `GET /api/v1/me/branches` | `main.py:448` | R | none — returns the **caller's own** accessible branches | `SR` | `S` |

**Row 30 is the answer, and it makes 27 and 28 odd.** A caller who needs a branch list for a picker is served by
`/me/branches` with no capability — correctly. Rows 27 and 28 instead expose the **organization-wide** branch list and a
**single branch record** to any authenticated principal in the org, with no capability, while the sibling write (row 29)
requires `branch.manage` and row 24's org read requires `org.read`. Same data family, three different answers.


#### C.2.3 Tenant configuration surfaces — 20 routes

Seven per-organization policy surfaces, all mounted under `/api/v1/orgs/{org_id}/…`, all on the **tenant** plane. Their
owning module decides one pattern and one exception: every write is `org.manage`, every read *should* be `org.read` —
and three of the seven reads are not.

| # | Method · mounted path | Source | R/W | Deciding capability | Tenant | Class |
|---|---|---|---|---|---|---|
| 31 | `GET …/announcement-config` | `announcement_config.py:378` | R | `org.read` | `PO` | `C` |
| 32 | `GET …/announcement-pack` | `announcement_config.py:474` | R | `queue.view` (`PACK_SELECTION_CAPABILITY`) | `PO` | `C` |
| 33 | `PUT …/announcement-config` | `announcement_config.py:518` | W | `org.manage` | `PO` | `C` |
| 34 | `POST …/announcement-config/rollback` | `announcement_config.py:588` | W | `org.manage` | `PO` | `C` |
| 35 | `GET …/appointment-config` | `appointment_config.py:216` | R | `org.read` | `PO` | `C` |
| 36 | `PUT …/appointment-config` | `appointment_config.py:243` | W | `org.manage` | `PO` | `C` |
| 37 | **`GET …/doctor-directory-config`** | `doctor_directory_config.py:68` | **R** | **none** | `PO` | **`A!`** |
| 38 | `PUT …/doctor-directory-config` | `doctor_directory_config.py:81` | W | `org.manage` | `PO` | `C` |
| 39 | **`GET …/queue-calling-config`** | `queue_calling_config.py:69` | **R** | **none** | `PO` | **`A!`** |
| 40 | `PUT …/queue-calling-config` | `queue_calling_config.py:82` | W | `org.manage` | `PO` | `C` |
| 41 | **`GET …/walk-in-config`** | `walk_in_config.py:158` | **R** | **none** | `PO` | **`A!`** |
| 42 | `PUT …/walk-in-config` | `walk_in_config.py:171` | W | `org.manage` | `PO` | `C` |
| 43 | `GET /api/v1/orgs/{org_id}/notification-config` | `notification_config.py:60` | R | `org.read` | `PO` | `C` |
| 44 | `PUT /api/v1/orgs/{org_id}/notification-config` | `notification_config.py:78` | W | `org.manage` | `PO` | `C` |
| 45 | `GET /api/v1/orgs/{org_id}/notification-status` | `notification_config.py:134` | R | `org.read` | `PO` | `C` |
| 46 | `GET …/doctor-name-announcement-config` | `doctor_name_announcement.py:261` | R | **none** *(documented: platform default lookup)* | `PO` | `A-DOC` |
| 47 | `PUT …/doctor-name-announcement-config` | `doctor_name_announcement.py:280` | W | `org.manage` | `PO` | `C` |
| 48 | `DELETE …/doctor-name-announcement-config/organization` | `doctor_name_announcement.py:318` | W | `org.manage` | `PO` | `C` |
| 49 | `GET /api/v1/orgs/{org_id}/branches/{branch_id}/doctor-name-announcement-config` | `doctor_name_announcement.py:360` | R | **none** *(same pattern)* | `PO`+`PB` | `A-DOC` |
| 50 | `PUT` same as row 49 | `doctor_name_announcement.py:374` | W | `org.manage` | `PO`+`PB` | `C` |

**The pattern is a 4-of-7 split, and it is not a design.** `announcement-config`, `appointment-config` and
`notification-config` reads require `org.read`; `doctor-directory-config`, `queue-calling-config` and `walk-in-config`
reads require nothing — while **every one of the seven writes** requires `org.manage`. A read that is open while its own
write is closed is the signature of an omission, not of a policy. Two further observations, recorded not fixed:

- Rows 46 and 49 are *consistent* with each other, and are the two the module documents as fallback lookups. They are
  classified `A-DOC` for that reason — but "the code says the fallback is intentional" is a claim this inventory
  reports, not one it accepts as a security decision. It is carried as an open question (§F.5).
- Row 32's gate is `queue.view` while its siblings in the same module use `org.read`. Reading an organization's
  announcement **pack** selection through the queue capability is defensible (the pack is what the queue announces), but
  it means a role with `queue.view` and no `org.read` may read a configuration surface. Recorded as observation
  `O-C2-2`.

#### C.2.4 Facility hierarchy — 17 routes

| # | Method · mounted path | Source | R/W | Deciding capability | Tenant | Class |
|---|---|---|---|---|---|---|
| 51 | `GET /api/v1/branches/{branch_id}/floors` | `facility.py:257` | R | `facility.read` | `PB` | `C` |
| 52 | `POST /api/v1/branches/{branch_id}/floors` | `facility.py:275` | W | `facility.manage` | `PB` | `C` |
| 53 | `PATCH /api/v1/floors/{floor_id}` | `facility.py:311` | W | `facility.manage` | `TO` + row's branch | `C` |
| 54 | `DELETE /api/v1/floors/{floor_id}` | `facility.py:358` | W | `facility.manage` | `TO` + row's branch | `C` |
| 55 | `GET /api/v1/branches/{branch_id}/departments` | `facility.py:392` | R | `facility.read` | `PB` | `C` |
| 56 | `POST /api/v1/branches/{branch_id}/departments` | `facility.py:411` | W | `facility.manage` | `PB` | `C` |
| 57 | `PATCH /api/v1/departments/{department_id}` | `facility.py:452` | W | `facility.manage` | `TO` + row's branch | `C` |
| 58 | `DELETE /api/v1/departments/{department_id}` | `facility.py:498` | W | `facility.manage` | `TO` + row's branch | `C` |
| 59 | `GET /api/v1/branches/{branch_id}/rooms` | `facility.py:558` | R | `facility.read` | `PB` | `C` |
| 60 | `POST /api/v1/branches/{branch_id}/rooms` | `facility.py:582` | W | `facility.manage` | `PB` | `C` |
| 61 | `PATCH /api/v1/rooms/{room_id}` | `facility.py:622` | W | `facility.manage` | `TO` + row's branch | `C` |
| 62 | `DELETE /api/v1/rooms/{room_id}` | `facility.py:683` | W | `facility.manage` | `TO` + row's branch | `C` |
| 63 | `GET /api/v1/orgs/{org_id}/specialties` | `facility.py:716` | R | `facility.read` | `PO` | `C` |
| 64 | `POST /api/v1/orgs/{org_id}/specialties` | `facility.py:735` | W | `facility.manage` | `PO` | `C` |
| 65 | `PATCH /api/v1/specialties/{specialty_id}` | `facility.py:770` | W | `facility.manage` | `TO` + row's org | `C` |
| 66 | `DELETE /api/v1/specialties/{specialty_id}` | `facility.py:815` | W | `facility.manage` | `TO` + row's org | `C` |
| 67 | `GET /api/v1/branches/{branch_id}/facility` | `facility.py:848` | R | `facility.read` | `PB` | `C` |

**This is the cleanest module in the service, and it is the template.** Seventeen routes, two capabilities
(`facility.read` for the five reads, `facility.manage` for the twelve writes), every branch-scoped entry point resolving
the branch through `_scoped_branch()` so a foreign branch is a **404**, and every row-addressed mutation
(`/floors/{id}`, `/rooms/{id}`, …) re-checking the row's branch against the token before touching it. Nothing is missing
and nothing is over-declared — the comparison that makes §C.2.3's 4-of-7 split look accidental.

#### C.2.5 Voice packs, tenant plane — 8 routes

| # | Method · mounted path | Source | R/W | Deciding capability | Tenant | Class |
|---|---|---|---|---|---|---|
| 68 | `GET /api/v1/voice-packs` | `voice_packs.py:330` | R | `org.read` | `TO` | `C` |
| 69 | `GET /api/v1/voice-packs/{pack_id}/manifest` | `voice_packs.py:361` | R | `queue.view` | `TO` | `C` |
| 70 | `GET /api/v1/voice-packs/{pack_id}/versions` | `voice_packs.py:382` | R | `org.read` | `TO` | `C` |
| 71 | `GET /api/v1/voice-packs/{pack_id}/preview` | `voice_packs.py:442` | R | `org.read` | `TO` | `C` |
| 72 | `GET /api/v1/voice-packs/{pack_id}/assets/{asset_path}` | `voice_packs.py:466` | R | `queue.view` | `TO` | `C` |
| 73 | `POST /api/v1/voice-packs` | `voice_packs.py:512` | W | `org.manage` | `BO` → validated | `C` |
| 74 | `POST /api/v1/voice-packs/{pack_id}/validate` | `voice_packs.py:680` | W | `org.manage` | `TO` | `C` |
| 75 | `POST /api/v1/voice-packs/{pack_id}/submit` | `voice_packs.py:692` | W | `org.manage` | `TO` | `C` |

The tenant half of the voice-pack lifecycle (draft → validate → submit) is `org.manage`; the platform half (rows 17–21:
approve, reject, publish, retire, availability) is `platform.admin`. The **split is correct and meaningful** — an
organization may author and submit a pack, only the platform may make it available — and it is the one place in the
inventory where a lifecycle is deliberately cut across the two planes.

**`organization` totals: `C` 55 · `A!` 5 (rows 27, 28, 37, 39, 41) · `A-DOC` 2 (rows 46, 49) · `S` 1 (row 30) = 63 ✓**

### C.3 `patient` — 4 routes (live: 4 ✓)

| # | Method · mounted path | Source | R/W | Deciding capability | Tenant | Class |
|---|---|---|---|---|---|---|
| 76 | `POST /api/v1/patients` | `patient/main.py:178` | W | `patient.create` | `TO` | `C` |
| 77 | `GET /api/v1/patients` | `patient/main.py:221` | R | `patient.read` | `TO` | `C` |
| 78 | `GET /api/v1/patients/{patient_id}` | `patient/main.py:286` | R | `patient.read` | `TO` | `C` |
| 79 | `PATCH /api/v1/patients/{patient_id}` | `patient/main.py:311` | W | `patient.update` | `TO` | `C` |

Four routes, four capability decisions, one tenant source. **No finding.** Note that `patient.update` is a capability
distinct from `patient.create`, so the read/create/update split is expressible in the matrix — which matters for `F-3`,
where similar distinctions exist for appointments but are not used consistently.

### C.4 `doctor` — 20 routes (live: 20 ✓)

| # | Method · mounted path | Source | R/W | Deciding capability | Tenant | Class |
|---|---|---|---|---|---|---|
| 80 | `POST /api/v1/doctors` | `main.py:86` | W | `doctor.*` (namespace wildcard) | `BO` → validated | `C` |
| 81 | `GET /api/v1/doctors` | `main.py:142` | R | **none** | `TO` | `A-DOC` |
| 82 | `GET /api/v1/doctors/{doctor_id}` | `main.py:214` | R | **none** | `TO` | `A-DOC` |
| 83 | `PATCH /api/v1/doctors/{doctor_id}` | `main.py:235` | W | `doctor.*` (namespace wildcard) | `TO` + row's org | `C` |
| 84 | `POST /api/v1/doctors/{doctor_id}/photo` | `profile.py:512` | W | `doctor.manage` | `TO` + row's org | `C` |
| 85 | `GET /api/v1/doctors/{doctor_id}/photo` | `profile.py:543` | R | **none** | `TO` + row's org | `A-DOC` |
| 86 | `DELETE /api/v1/doctors/{doctor_id}/photo` | `profile.py:565` | W | `doctor.manage` | `TO` + row's org | `C` |
| 87 | `GET /api/v1/doctors/{doctor_id}/specialties` | `profile.py:603` | R | **none** | `TO` + row's org | `A-DOC` |
| 88 | `POST /api/v1/doctors/{doctor_id}/specialties` | `profile.py:618` | W | `doctor.manage` | `TO` + row's org | `C` |
| 89 | `DELETE /api/v1/doctors/{doctor_id}/specialties/{specialty_id}` | `profile.py:658` | W | `doctor.manage` | `TO` + row's org | `C` |
| 90 | `PUT /api/v1/doctors/{doctor_id}/specialties` | `profile.py:688` | W | `doctor.manage` | `TO` + row's org | `C` |
| 91 | `GET /api/v1/doctors/{doctor_id}/branches` | `profile.py:760` | R | **none** | `TO` + row's org | `A-DOC` |
| 92 | `POST /api/v1/doctors/{doctor_id}/branches` | `profile.py:774` | W | `doctor.manage` | `TO` + row's org | `C` |
| 93 | `PATCH /api/v1/doctors/{doctor_id}/branches/{assignment_id}` | `profile.py:825` | W | `doctor.manage` | `TO` + row's org | `C` |
| 94 | `DELETE /api/v1/doctors/{doctor_id}/branches/{assignment_id}` | `profile.py:874` | W | `doctor.manage` | `TO` + row's org | `C` |
| 95 | `POST /api/v1/doctors/{doctor_id}/verification` | `profile.py:906` | W | `doctor.manage` | `TO` + row's org | `C` |
| 96 | `GET /api/v1/orgs/{org_id}/registration-policy` | `profile.py:952` | R | `doctor.manage` | `PO` | `C` |
| 97 | `PATCH /api/v1/orgs/{org_id}/registration-policy` | `profile.py:967` | W | `org.manage` | `PO` | `C` |
| 98 | `GET /api/v1/orgs/{org_id}/doctor-mobile-policy` | `profile.py:1004` | R | `doctor.manage` | `PO` | `C` |
| 99 | `PATCH /api/v1/orgs/{org_id}/doctor-mobile-policy` | `profile.py:1025` | W | `org.manage` | `PO` | `C` |

**Five reads with no capability decision (81, 82, 85, 87, 91)** — the largest single cluster of `A-DOC` rows in the
inventory. There is a coherent rationale: a doctor directory, a doctor's photograph, their specialities and their branch
list are all needed by booking and worklist screens, so gating them on `doctor.manage` (an administration capability)
would break ordinary use. **But "the screen needs it" is not a capability decision**, and this inventory does not
pretend it is: `VS-01`'s authorization work should decide whether a read-only `doctor.read` capability is introduced.
Walking the matching rule (`permissions.py:241–245`) shows the cost is low, and shows that the direction is easy to
misread — see `F-4`:

- a role granted `doctor.read` **cannot** reach rows 80/83. Their required resource is the literal string `doctor.*`, and
  `doctor.read` neither equals it nor ends in `*`;
- `org_admin`, `branch_admin` and `super_admin` already hold `doctor.*`, so they would satisfy a new `doctor.read`
  automatically. No extra grant is needed for them, and none can be withheld from them later.

**Correction to an earlier reading of the wildcard risk (`O-C4-1`).** A previous draft of this section claimed that
introducing `doctor.read` would *also* open doctor creation and update (rows 80/83). **That was wrong**, and the
correction is left visible because the same misreading is likely to recur: the `*` pattern is a **role-side** grant that
satisfies *narrower* resource names (`doctor.*` grants `doctor.read`), never a resource-side wildcard that reaches wider
capabilities (`doctor.read` does not grant `doctor.*`). What is true, and what `O-C4-1` now records, is the opposite
asymmetry: rows 80 and 83 are gated on the literal `doctor.*` string, so decomposing the namespace into
`doctor.read`/`doctor.manage` in the matrix **fails both writes closed** until the two decorators are rewritten. A
decomposition done in `PERMISSIONS` alone would silently disable doctor creation and update. **Not changed here.**


### C.5 `scheduling` — 22 routes (live: 22 ✓)

| # | Method · mounted path | Source | R/W | Deciding capability | Tenant | Class |
|---|---|---|---|---|---|---|
| 100 | `POST /api/v1/schedules` | `main.py:191` | W | `require_any_permission("schedule.*", "schedule.session.create")` | `BO` → validated | `C` |
| 101 | **`GET /api/v1/schedules`** | `main.py:312` | **R** | **none** | `TO` + `QB` | **`A!`** |
| 102 | **`GET /api/v1/schedules/{schedule_id}`** | `main.py:342` | **R** | **none** | `TO` | **`A!`** |
| 103 | `PATCH /api/v1/schedules/{schedule_id}` | `main.py:360` | W | `schedule.*` (namespace wildcard) | `TO` | `C` |
| 104 | **`GET /api/v1/schedules/{schedule_id}/available-slots`** | `main.py:446` | **R** | **none** | `TO` | **`A!`** |
| 105 | **`GET /api/v1/schedules/{schedule_id}/sessions`** | `sessions.py:713` | **R** | **none** | `TO` | **`A!`** |
| 106 | `POST /api/v1/schedules/{schedule_id}/sessions` | `sessions.py:735` | W | `require_any_permission("schedule.manage", "schedule.session.create")` | `TO` | `C` |
| 107 | `POST /api/v1/branches/{branch_id}/sessions/preview` | `sessions.py:813` | W *(dry run)* | `require_any_permission("schedule.manage", "schedule.session.create")` | `PB` | `C` |
| 108 | `PATCH /api/v1/sessions/{session_id}` | `sessions.py:893` | W | `schedule.manage` | `TO` | `C` |
| 109 | `DELETE /api/v1/sessions/{session_id}` | `sessions.py:994` | W | `schedule.manage` | `TO` | `C` |
| 110 | **`GET /api/v1/branches/{branch_id}/sessions`** | `sessions.py:1030` | **R** | **none** | `PB` | **`A!`** |
| 111 | **`GET /api/v1/doctors/{doctor_id}/sessions`** | `sessions.py:1064` | **R** | **none** | `TO` + row's org | **`A!`** |
| 112 | `POST /api/v1/schedules/{schedule_id}/blocks` | `blocks.py:199` | W | `schedule.manage` | `TO` | `C` |
| 113 | **`GET /api/v1/schedules/{schedule_id}/blocks`** | `blocks.py:244` | **R** | **none** | `TO` | **`A!`** |
| 114 | `DELETE /api/v1/schedules/{schedule_id}/blocks/{block_id}` | `blocks.py:279` | W | `schedule.manage` | `TO` | `C` |
| 115 | `POST /api/v1/schedules/{schedule_id}/requests` | `requests.py:283` | W | `schedule.request` (module constant) | `TO` | `C` |
| 116 | **`GET /api/v1/schedules/{schedule_id}/requests`** | `requests.py:353` | **R** | **none** | `TO` | **`A!`** |
| 117 | **`GET /api/v1/schedule-requests`** | `requests.py:380` | **R** | **none** | `TO` + `QB` | **`A!`** |
| 118 | **`GET /api/v1/schedule-requests/{request_id}/impact`** | `requests.py:444` | **R** | **none** | `TO` | **`A!`** |
| 119 | `POST /api/v1/schedule-requests/{request_id}/approve` | `requests.py:483` | W | `schedule.approve` (module constant) | `TO` | `C` |
| 120 | `POST /api/v1/schedule-requests/{request_id}/reject` | `requests.py:577` | W | `schedule.approve` (module constant) | `TO` | `C` |
| 121 | `POST /api/v1/schedule-requests/{request_id}/withdraw` | `requests.py:617` | W | `schedule.request` (module constant) | `TO` | `C` |

**Ten reads with no capability, all twelve writes gated — this is the sharpest single asymmetry in the system.** Every
scheduling *mutation* declares a capability (`schedule.*`, `schedule.manage`, `schedule.session.create`,
`schedule.request`, `schedule.approve`). Every scheduling *read* declares nothing: schedules, one schedule, available
slots, sessions by schedule, sessions by branch, sessions by doctor, blocks, requests, the request queue, and a
request's impact. They are org-scoped and branch-scoped through the token (`TO`/`PB`/`QB`), so the exposure is
**within** the tenant — but any authenticated staff member, including one whose role holds no scheduling capability at
all, can read the whole clinic's availability, leave requests and blocked dates.

This is the cluster `VS-01` was designed to expose, and it is where an authorization decision is genuinely owed: either
`schedule.read` is introduced (and `schedule.*` narrowed), or the open reads are ratified as deliberate. **`WPA-1`
records the asymmetry; it does not decide it.**

The same namespace-wildcard caveat as `O-C4-1` applies to row 103: `schedule.*` today resolves to a known set of
capabilities, one of which is `schedule.session.create` — a narrow front-desk capability. Whether `schedule.*` should gate a session edit at all — rather than `schedule.manage` — is a question for §F.4, not a
defect this inventory asserts.

### C.6 `appointment` — 28 routes (live: 28 ✓)

| # | Method · mounted path | Source | R/W | Deciding capability | Tenant | Class |
|---|---|---|---|---|---|---|
| 122 | `POST /api/v1/appointments` | `main.py:1051` | W | `appointment.create` | `BO` → validated | `C` |
| 123 | `GET /api/v1/appointments` | `main.py:1386` | R | `appointment.read` | `TO` | `C` |
| 124 | `GET /api/v1/appointments/matches` | `main.py:1474` | R | `appointment.read` | `TO` | `C` |
| 125 | `GET /api/v1/appointments/list` | `main.py:1537` | R | `appointment.read` | `TO` | `C` |
| 126 | `GET /api/v1/appointments/{appointment_id}` | `main.py:1632` | R | `appointment.read` | `TO` | `C` |
| 127 | `PATCH /api/v1/appointments/{appointment_id}/status` | `main.py:1668` | W | `appointment.modify` | `TO` | `C` |
| 128 | `POST /api/v1/appointments/{appointment_id}/cancel` | `main.py:1690` | W | `appointment.modify` | `TO` | `C` |
| 129 | `POST /api/v1/appointments/{appointment_id}/reschedule` | `main.py:1745` | W | `appointment.modify` | `TO` | `C` |
| 130 | `POST /api/v1/appointments/{appointment_id}/check-in` | `main.py:1896` | W | `appointment.check_in` | `TO` | `C` |
| 131 | `POST /api/v1/appointments/{appointment_id}/no-show` | `main.py:1985` | W | `appointment.modify` | `TO` | `C` |
| 132 | `GET /api/v1/appointments/{appointment_id}/attendance` | `main.py:2040` | R | `appointment.read` | `TO` | `C` |
| 133 | `POST /api/v1/appointments/walk-in` | `main.py:2094` | W | `appointment.create` | `BO` → validated | `C` |
| 134 | `POST /api/v1/appointments/{appointment_id}/transfer` | `main.py:2230` | W | `appointment.modify` | `TO` | `C` |
| 135 | **`GET /api/v1/dashboard/today`** | `dashboard.py:118` | **R** | **none** | `TO` | **`A!`** |
| 136 | **`GET /api/v1/dashboard/period`** | `dashboard.py:228` | **R** | **none** | `TO` | **`A!`** |
| 137 | `GET /api/v1/dashboard/audit` | `dashboard.py:299` | R | `audit.read` | `TO` | `C` |
| 138 | `GET /api/v1/reports/operational` | `reports.py:422` | R | `appointment.read` | `TO` | `C` |
| 139 | `GET /api/v1/reports/operational.csv` | `reports.py:434` | R | `appointment.read` | `TO` | `C` |
| 140 | `GET /api/v1/symptoms` | `symptoms.py:319` | R | `symptom.read` | `—` | `C` |
| 141 | `GET /api/v1/symptoms/onset-options` | `symptoms.py:366` | R | `symptom.read` | `—` | `C` |
| 142 | `POST /api/v1/appointments/{appointment_id}/tracking-token` | `tracking.py:189` | W | `appointment.modify` | `TO` | `C` |
| 143 | `POST /api/v1/appointments/{appointment_id}/tracking-token/revoke` | `tracking.py:238` | W | `appointment.modify` | `TO` | `C` |
| 144 | `GET /api/v1/track/{token}` | `tracking.py:268` | R | **none — public** | `TK` | `P` |
| 145 | `GET /api/v1/track/{token}/qr` | `tracking.py:321` | R | **none — public** | `TK` | `P` |
| 146 | `GET /api/v1/worklist/day` | `worklist.py:213` | R | `appointment.read` | `TO` | `C` |
| 147 | `GET /api/v1/worklist/upcoming` | `worklist.py:293` | R | `appointment.read` | `TO` | `C` |
| 148 | `GET /api/v1/worklist/patients/{patient_id}/appointments` | `worklist.py:406` | R | `patient.read` **and** `appointment.read` *(in body)* | `TO` + doctor scope | `C*` |
| 149 | `GET /api/v1/worklist/branches` | `worklist.py:597` | R | `appointment.read` | `TO` | `C` |

**Two dashboard reads are the aggregate gap (`F-2.2`).** `/dashboard/today` and `/dashboard/period` are the two
highest-traffic reads in the system and the only appointment-domain routes with no capability — while
`/dashboard/audit` (row 137) *does* require `audit.read`, and every report (138, 139) requires `appointment.read`. A
principal with no appointment capability can therefore see today's or a period's aggregate operational picture but not
the underlying list. Aggregates are not harmless — they expose counts by doctor, branch and status — and this is the one
place where the missing decision is most likely to be *unintended*, because the neighbouring route proves the intended
pattern.

**The two public routes are correct and well built.** `GET /track/{token}` and its QR are the only public *data* reads
besides the queue display. They are protected by a self-describing tracking token (`common.tracking_tokens`) that is
revocable (row 143) and never by an enumerable identifier, and they return a deliberately reduced projection. Classified
`P` with tenant source `TK`, not `A!` — this is one of the few places a design decision is visible in the code.

### C.7 `queuing` — 17 routes (live: 17 ✓)

| # | Method · mounted path | Source | R/W | Deciding capability | Tenant | Class |
|---|---|---|---|---|---|---|
| 150 | **`GET /api/v1/queue`** | `main.py:278` | **R** | **none** | `TO` + `QB` | **`A!`** |
| 151 | `POST /api/v1/queue/check-in` | `main.py:348` | W | `appointment.check_in` | `TO` | `C` |
| 152 | `POST /api/v1/queue/enqueue` | `main.py:486` | W | `queue.checkin` | `TO` | `C` |
| 153 | `PATCH /api/v1/queue/{entry_id}` | `main.py:645` | W | `queue.consult` **or** `queue.manage` *(in body, `check_granted`)* | `TO` | `C*` |
| 154 | `POST /api/v1/queue/reorder` | `main.py:735` | W | `queue.reorder` | `TO` | `C` |
| 155 | **`GET /api/v1/queue/history`** | `main.py:808` | **R** | **none** | `TO` + `QB` | **`A!`** |
| 156 | `POST /api/v1/queue/{entry_id}/priority` | `priority.py:432` | W | `queue.reorder` *(in body, line 301)* | `TO` | `C*` |
| 157 | `POST /api/v1/queue/{entry_id}/missed-turn` | `recovery.py:152` | W | `queue.recover` | `TO` | `C` |
| 158 | `POST /api/v1/queue/{entry_id}/recover` | `recovery.py:201` | W | `queue.recover` | `TO` | `C` |
| 159 | `GET /api/v1/queue/{entry_id}/slip` | `slip.py:359` | R | `queue.view` | `TO` | `C` |
| 160 | `POST /api/v1/queue/{entry_id}/slip/print` | `slip.py:378` | W *(records a print)* | `SLIP_CAPABILITIES` *(in body, `may_print_slip`, line 394)* | `TO` | `C*` |
| 161 | `POST /api/v1/queue/announcements/{delivery_id}/outcome` | `announcements.py:201` | W | `ANNOUNCE_CAPABILITIES` *(in body, line 139)* | `TO` | `C*` |
| 162 | `POST /api/v1/queue/{entry_id}/announcement` | `announcements.py:279` | W | `ANNOUNCE_CAPABILITIES` *(in body, line 139)* | `TO` | `C*` |
| 163 | `GET /api/v1/queue/displays` | `displays.py:347` | R | `queue.display.manage` *(in body, line 164)* | `TO` | `C*` |
| 164 | `POST /api/v1/queue/displays` | `displays.py:370` | W | `queue.display.manage` *(in body, line 164)* | `TO` | `C*` |
| 165 | `PATCH /api/v1/queue/displays/{display_id}` | `displays.py:419` | W | `queue.display.manage` *(in body, line 164)* | `TO` | `C*` |
| 166 | `GET /api/v1/queue/display/{org_code}/{branch_code}` | `display.py:386` | R | **none — public** | path codes + rate limit | `P` |

**Eight of the seventeen decide in the body, and that is the right call here.** The queue is where a refusal must be
*seen*: `displays.py`, `priority.py` and `announcements.py` write a `*.denied` audit row naming actor, capability and
branch before refusing, which is materially more useful in an operations review than a bare 403 at the signature. Those
eight routes are capability-covered (§B.5), not gaps.

**Two gaps, and both are reads.** `GET /queue` (row 150) and `GET /queue/history` (row 155) expose the live and
historical queue of any doctor in the caller's organization to any authenticated principal. The sibling reads
`/queue/{id}/slip` (row 159, `queue.view`), `/queue/displays` (row 163, `queue.display.manage`) and the print (row 160,
`SLIP_CAPABILITIES`) all decide, so the absence is not a house style — and `/queue` is the single most frequently polled
endpoint in the frontend, which is exactly why its missing decision deserves a ruling rather than an assumption.

**Row 160 corrects an earlier draft of this document, and the correction is the point.** It was first classified `A!` on
the strength of its signature (`Depends(get_current_user)` and nothing else). Reading the handler shows
`_authorise_slip(auth, entry)` at `slip.py:394`, refusing 403 unless `may_print_slip()` finds one of
`SLIP_CAPABILITIES = ("queue.manage", "queue.checkin", "queue.consult", "appointment.check_in")` **for the entry's own
branch**. It is `C*`, and the inventory's counts were corrected from `132 / 28 / 21` to `133 / 27 / 20` because of it.
The lesson is recorded rather than hidden: **a signature-only scan under-reports coverage**, which is why every one of
the 27 no-capability rows was read in the body before it was classified as one.

**Row 166 is correct and carefully built.** The public board is keyed on organization *code* and branch *code* rather
than on UUIDs, is rate-limited at the route (`_dqds_rate_limit`), returns zero patient PII, and — subject of §B.4's note
— explicitly refuses `POST`/`PUT`/`PATCH`/`DELETE` rather than relying on a default 405. It is the one public surface in
the system that was designed with its threat model written down.

**`queuing` totals: `C` 6 · `C*` 8 · `A!` 2 · `P` 1 = 17 ✓**

### C.8 `audit` — 2 routes (live: 2 ✓)

| # | Method · mounted path | Source | R/W | Deciding capability | Tenant | Class |
|---|---|---|---|---|---|---|
| 167 | `GET /api/v1/audit/organization/{org_id}` | `main.py:85` | R | `audit.read` | `PO` | `C` |
| 168 | `GET /api/v1/audit/{target_id}` | `main.py:101` | R | `audit.read` | `TO` | `C` |

Two routes, one capability, no exceptions — and the read is of the **append-only trail**, which §3 makes non-negotiable.
Both are `C`; the module needs nothing from `VS-01`. The only observation worth recording is scale rather than
authorization: `/audit/organization/{org_id}` is unbounded in the sense that its paging is the caller's responsibility,
and an `audit.read` holder can read the whole organization's history. That is the intended semantics of the capability,
not a defect.

### C.9 `backend/app` and the health probes — 3 routes

| # | Method · mounted path | Source | R/W | Deciding capability | Tenant | Class |
|---|---|---|---|---|---|---|
| 169 | `GET /` | `backend/app/main.py:20` | R | **none — public** | `—` | `P` |
| 170 | `GET /health` | `backend/common/health.py:35` | R | **none — public** *(liveness)* | `—` | `P` |
| 171 | `GET /health/ready` | `backend/common/health.py:39` | R | **none — public** *(readiness)* | `—` | `P` |

The two probes are installed into every service by `install_health(app, service)` (`common/health.py:32`) and hidden from
the schema (`include_in_schema=False`) — the reason the static scan finds them and the runtime does not. Neither returns
tenant data, neither touches the database beyond a readiness check, and hiding them from `openapi.json` is a deliberate
choice rather than an omission. Classified `P` on all three counts.

### C.10 Cross-check of the per-service subtotals

| Service | Rows | Live ops | `C` | `C*` | `S` | `P` | `A-DOC` | `A!` |
|---|---|---|---|---|---|---|---|---|
| `identity` | 1–12 | 12 ✓ | 7 | — | 3 | 1 | — | 1 |
| `organization` | 13–75 | 63 ✓ | 55 | — | 1 | — | 2 | 5 |
| `patient` | 76–79 | 4 ✓ | 4 | — | — | — | — | — |
| `doctor` | 80–99 | 20 ✓ | 15 | — | — | — | 5 | — |
| `scheduling` | 100–121 | 22 ✓ | 12 | — | — | — | — | 10 |
| `appointment` | 122–149 | 28 ✓ | 23 | 1 | — | 2 | — | 2 |
| `queuing` | 150–166 | 17 ✓ | 6 | 8 | — | 1 | — | 2 |
| `audit` | 167–168 | 2 ✓ | 2 | — | — | — | — | — |
| `backend/app` + health | 169–171 | — *(3 are the reconciled difference)* | — | — | — | 3 | — | — |
| **Total** | **171** | **168 mounted + 3 reconciled** | **124** | **9** | **4** | **7** | **7** | **20** |

Columns sum to the §B.5 totals: `124 + 9 + 4 + 7 + 7 + 20 = 171` ✔, and each service's row count equals its live
operation count, `backend/app` and the probes excepted and explained in §B.4.

**Two services need nothing from `VS-01`** (`patient`, `audit`), **one is the template** (`organization`'s facility
hierarchy, rows 51–67), **one is the model of an auditable refusal** (`queuing`, `C*` 8), and **two carry almost all of
the deficiency** — `scheduling` (10 of the 20 `A!` rows are its reads) and `organization` (5). The remaining five are
spread across `identity` (1), `appointment` (2) and `queuing` (2).

---

## §D — The two distributions `VS-01` needs

### D.1 Read/write: every write decides; the undecided routes are all reads

| | Total | Capability-decided | No capability, by design (`S`/`P`) | No capability, undecided (`A-DOC`/`A!`) |
|---|---|---|---|---|
| **Reads (`R`)** | **81** | 45 | 9 | **27** |
| **Writes (`W`)** | **90** | 88 | 2 | **0** |
| **Total** | **171** | **133** | **11** | **27** |

The single most important number in this table is the **zero** in the bottom-right. **No state-changing route in AMSDP
is reachable without an authorization decision** — the two exceptional writes are `POST /staff/login` (row 1, public by
necessity, credential verification) and `POST /staff/session/branch` (row 2, which can only *narrow* the caller's own
token to a branch they already hold, and which is audited). Whatever `VS-01` concludes about the 27 read gaps, the write
surface is already sound, and an implementer working from this inventory does not need to re-audit it.

The 27 undecided reads are 33.3 % of all reads and 15.8 % of the surface — that is where an authorization change would
actually land.

### D.2 Tenant-context source: where the 171 rows get their tenant from

| Source | Routes | Which ones |
|---|---|---|
| `TO` alone (token org) | **74** | the bulk of every service's ordinary CRUD |
| `TO` + the **row's** org re-check | **14** | `doctor` 83–95, `scheduling` 111 |
| `TO` + path branch | **6** | `organization` 53, 54, 57, 58, 61, 62 |
| `TO` + path org | **2** | `organization` 65, 66 |
| `TO` + query branch (`QB`) | **3** | `scheduling` 101, 117; `queuing` 150 |
| `TO` + doctor scope only | **1** | `appointment` 148 |
| `PO` (path org, scope-checked) | **28** | platform config, org policy, facility, audit 167 |
| `PO` + `PB` | **2** | `organization` 49, 50 |
| `PB` (path branch, scope-checked) | **11** | facility reads/writes, sessions by branch |
| `BO` (body org, validated) | **7** | identity 4; organization 22, 26, 73; doctor 80; scheduling 100; appointment 122 |
| `SR` (self-record) | **4** | identity 2, 3, 8; organization 30 |
| `TK` (tracking token) | **2** | appointment 144, 145 |
| public path codes | **1** | queuing 166 |
| `—` (no tenant data) | **16** | identity 1, 9; organization 13–21; appointment 140, 141; app 169–171 |
| **Total** | **171** | ✔ |

**The tenant boundary itself is in good order.** No route trusts an `organization_id` from the request body without
validating it against the token (the seven `BO` rows all do), no route derives the tenant from a path segment without a
scope check (every `PO`/`PB` route calls `require_org_access()` / `require_branch_access()` or the `_scoped_*` helper,
and answers **404**), and the only routes that take the tenant from the *client* are the two tracking-token reads and the
public display, each of which is designed around a non-enumerable opaque identifier. **`F-6` records the `BO` pattern as
a structural risk, not a live leak** — the validation is present and correct in all seven rows today.

**The exposure this inventory measured is not multi-tenancy. It is intra-tenant capability granularity** — which is
precisely the question `VS-01` was opened for, and the reason 27 undecided routes matter more than any single cross-tenant
concern.

---

## §E — The capability matrix, against the routes that use it

### E.1 What actually decides the 133 rows

**32 distinct capability names decide a route.** In family order: `staff.read`, `staff.manage`; `platform.admin`;
`org.create`, `org.read`, `org.manage`; `branch.manage`; `facility.read`, `facility.manage`; `patient.create`,
`patient.read`, `patient.update`; `doctor.*`, `doctor.manage`; `schedule.*`, `schedule.manage`, `schedule.session.create`,
`schedule.request`, `schedule.approve`; `appointment.create`, `appointment.read`, `appointment.modify`,
`appointment.check_in`; `queue.view`, `queue.checkin`, `queue.consult`, `queue.manage`, `queue.reorder`, `queue.recover`,
`queue.display.manage`; `audit.read`; `symptom.read`.

Four of those are not literal strings on a decorator but module constants, and the inventory counts them as declared:
`PACK_SELECTION_CAPABILITY` = `queue.view`; `REQUEST_CAPABILITY` = `schedule.request`; `REVIEW_CAPABILITY` =
`schedule.approve`; `SLIP_CAPABILITIES` = `("queue.manage", "queue.checkin", "queue.consult", "appointment.check_in")`.

### E.2 Capabilities the matrix grants that **no route declares** — the most useful section in this report

`common/permissions.py` defines **40** capability tokens. **Eleven of them are never the deciding capability of any
route** — nine rows below, because the three bare namespaces share one row:

| Capability | Granted to | Declared by any route? | Consequence |
|---|---|---|---|
| **`branch.read`** | `branch_admin` (`permissions.py:73`) | **no** | The capability that exists *precisely* for rows 27 and 28 — `GET /orgs/{id}/branches` and `GET /branches/{id}` — is held by `branch_admin` and used by nothing. Those two routes are `A!` (§F.2.4). **The fix for them already exists in the matrix.** |
| **`schedule.read`** | `doctor` (`permissions.py:126`) | **no** | The ten open scheduling reads (§F.2.3) have a capability waiting for them. A doctor role holds `schedule.read` today and it decides nothing — because `GET /schedules` and its nine siblings declare no capability at all. |
| `patient.search` | org_admin, branch_admin, receptionist, doctor, assistant | no *(`patient.read` covers listing)* | Harmless today; matters if search is ever separated from listing. |
| `queue.reposition` | receptionist, doctor | no *(both recover routes use `queue.recover`)* | Not a gap; recorded so the matrix is not read as fully used. |
| `appointment.create_unscheduled` | receptionist, doctor, + delegable | no *(checked **inside** the booking handler, `appointment/main.py:1719`)* | Correct design — the capability selects a workflow, it does not open a route. |
| `appointment.book_cross_branch` | delegable only | no *(checked in-handler, `appointment/main.py:439`)* | As above. |
| `symptom.manage` | super_admin, org_admin, branch_admin | **no** | The symptom catalogue is read-only over HTTP: two `symptom.read` routes, **no route to create, edit or retire an entry**. A granted capability with no endpoint. |
| `queue.*`, `patient.*`, `appointment.*` (bare namespaces) | super_admin, org_admin | n/a — namespaces | Used only as wildcard grants, never as a literal gate. Expected. |
| `platform.cross_org` | `super_admin`, `platform_*` roles | **no** | Nothing in the HTTP surface gates on it; cross-org access is decided by `is_platform_admin` (`auth.py:309`), i.e. by `platform.admin`. |

**Two of these ten are findings in their own right and are carried into §F** — `branch.read` (F-2.4) and `schedule.read`
(F-2.3). Both are cases where an authorization change is **a one-line decorator using a capability that already exists**,
not a new capability, not a schema change, and not a frontend change. That materially reduces the cost of the `VS-01`
remediation, and it is the single most useful fact `WPA-1` produced.

**`symptom.manage` is recorded as observation `O-E-1`, not a finding:** a granted capability with no route is a
*missing feature*, not an authorization defect, and inventing the CRUD endpoints it implies is outside `WPA-1`.

### E.3 Five capability names exist only inside a namespace wildcard

Scanning the module constants turned up capability names that the code checks but that **no explicit grant list
contains**, so they are satisfied solely by a `<namespace>.*` wildcard:

| Capability checked in code | Where | Satisfied by | Not held by |
|---|---|---|---|
| `schedule.manage` | `scheduling/main.py:215`, `:280` (in-handler) | `schedule.*` (super_admin, org_admin, branch_admin) | receptionist, doctor — intended |
| `schedule.approve` | `REVIEW_CAPABILITY` (`scheduling/requests.py:79`) | `schedule.*` | doctor (which is the point: a doctor requests, an administrator approves) |
| `queue.display.manage` | `DISPLAY_MANAGE` (`queuing/displays.py:164`) | `queue.*` | doctor, assistant — intended |
| `appointment.cancel_late` | `cancellation.py:52`, used in-handler at `appointment/main.py:1720` | `appointment.*` | **receptionist** — a late cancellation therefore needs an org/branch administrator, and the handler reports the requirement to the client at `main.py:1731` |
| `appointment.overbook` | `overbooking.py:54`, used in-handler at `appointment/main.py:857` | `appointment.*` | **receptionist** — overbooking likewise needs an administrator |

Two of these, `appointment.cancel_late` and `appointment.overbook`, are **absent from `PERMISSIONS` altogether** — they
are code-level capability names whose only authority comes from `appointment.*`. Neither is a route gate: the late
cancellation is decided inside `POST /api/v1/appointments/{id}/cancel`, which is gated on `appointment.modify`
(`appointment/main.py:1690–1720`), and overbooking is decided by the helper `_overbook_gate` (`main.py:845–858`), which
the booking and modify routes call. Nothing in this report changes either. They are recorded because they are the
mechanism `F-4` warns about, seen from the other side: a capability name's meaning today is whatever the wildcard happens
to cover, and the matrix itself does not say so.

---

### E.4 Who holds what — the tenant roles, laid out against the rows

Read directly from `PERMISSIONS` (`permissions.py:37–159`). This is the table `VS-01` needs, because an "open" route in
§B–§D is reachable by **every role in the column**, while a gated route is reachable only by the roles that hold the
capability.

| Role | Administrative | Clinical / operational | Read | Notably **not** held |
|---|---|---|---|---|
| `super_admin` | `platform.*`, `org.create/read/manage`, `branch.read/manage`, `facility.read/manage`, `symptom.read/manage`, `staff.read/manage`, `audit.read` | `patient.*`, `doctor.*`, `schedule.*`, `appointment.*`, `queue.*` | all | nothing |
| `org_admin` | `org.create`, `org.read`, `org.manage`, `branch.manage`, `facility.read/manage`, `symptom.read/manage`, `staff.read/manage`, `audit.read` | `patient.read/search/create/update`, `doctor.*`, `schedule.*`, `appointment.*`, `queue.*` | all but `branch.read` | **`branch.read`** |
| `branch_admin` | `branch.read`, `facility.read/manage`, `staff.read`, `symptom.read/manage`, `audit.read` | `patient.read/search/create/update`, `doctor.*`, `schedule.*`, `appointment.*`, `queue.*` | branch reads | **`org.read`**, `staff.manage`, `org.manage` |
| `receptionist` | `facility.read`, `symptom.read` | `appointment.create/read/modify/check_in/create_unscheduled`, `queue.view/reorder/checkin/manage/recover/reposition`, `schedule.session.create` | `patient.read/search` | `staff.read`, `audit.read`, every `schedule.*` except `session.create` |
| `doctor` | `facility.read`, `symptom.read` | `appointment.read/create/check_in/create_unscheduled`, `queue.view/consult/recover/reposition`, `schedule.request` | `patient.read/search`, `schedule.read` | `appointment.modify`, `queue.manage`, `queue.checkin`, `staff.read` |
| `assistant` | `facility.read`, `symptom.read` | `appointment.read`, `appointment.check_in`, `queue.view` | `patient.read/search` | `queue.checkin`, `queue.consult`, `appointment.create` |

Three asymmetries worth naming, none of them a route defect but all of them things a remediation must decide about:

- **`branch_admin` cannot read its own organization.** It holds `branch.read` but not `org.read`, so `GET /orgs/{id}`
  (row 20) answers 403/404 for the role that administers a branch of it. Today rows 27–28 being open hides part of this;
  closing them with `branch.read` will not hide row 20.
- **`org_admin` is the only administrator without `branch.read`** — the exact capability `branch.read` exists for. If
  rows 27–28 are closed on `branch.read` without also granting it to `org_admin`, org administrators lose branch reads
  they can perform today. **This is the one place where a naive fix would be a regression**, and it is flagged in `F-2.4`.
- **An assistant's check-in authority is complete, and the queue route proves it.** It holds `appointment.check_in` and
  not `queue.checkin`, which looks like an asymmetry until the two check-in routes are read: `POST
  /api/v1/appointments/{id}/check-in` (row 130) **and** `POST /api/v1/queue/check-in` (row 151) are **both** gated on
  `appointment.check_in` (§C.6 and §C.7). The `permissions.py:154` comment ("may check in patients for the doctor(s) they are
  assigned to") is therefore satisfiable through either path. No finding; recorded as `O-E-2` because a queue write gated
  on an appointment capability is a deliberate cross-plane grant that the matrix does not comment on.


---

## §F — Findings

**Severity scale used in this section** (defined here so it is not read as a vendor convention): **High** — a capability
the matrix clearly intends exists and is not enforced, on routes that read or change tenant operational data; **Medium** —
data or an operation reaches a role it was probably not meant for, or the model is ambiguous enough that two reviewers
would classify it differently; **Low** — an implicit decision with no plausible misuse today; **Informational** —
documentation or structure, no behavioural claim.

Every finding below is **read from the code in this tree**. None was verified against a running system, because
`GATE-TESTDB` and `GATE-PROTECTED-FE` are unmet (§G). No finding is a claim that an exploit was demonstrated.

### F-1 — `org.create` is held by a tenant administrator; `POST /api/v1/orgs` has no guard (row 22) — **High** — **REMEDIATED 2026-12-11 by `POB-29`**

`permissions.py:54` grants `org.create` to `org_admin` as well as to `super_admin` (line 42). Row 22
(`organization/main.py:232`) is gated on `org.create` and nothing else: no `require_org_access`, no super-admin
condition, and no other tenant derivation — an organization being created has no prior tenant to check against, so the
request body *is* the new tenant.

Two consequences, and one that is *not* a consequence:

- **A tenant administrator can provision a new organization.** Tenant provisioning is described in the matrix itself as
  a platform act — `PLATFORM_CAPABILITIES`' comment (`permissions.py:27–29`) reserves it for platform administration and
  the Q-1 note says "No other role may hold these". The grant to `org_admin` contradicts that comment. An
  `organization.created` audit event is recorded with the actor, so the act is attributable.
- **The growth is unbounded and unbilled.** Nothing limits how many organizations one tenant administrator may create.
- **It is not privilege escalation into the new tenant.** The actor's token still names their own organization, and
  `GET /orgs` filters non-super-admins to their own org (`main.py:263`), so the creator cannot read what they created.
  This is why the finding is **High** and not Critical: it is a provisioning and billing-integrity gap, not a data breach.

**No change is made here.** `org.create` belongs to an approved RBAC decision (PO-RBAC-02/05), so widening or narrowing
it is an owner decision, not an inventory decision. `VS-01` carries it as a question, not a task: *should `org.create`
remain with `org_admin`, or move to `super_admin`/platform roles alone?*

#### F-1 — status update: the question was answered, and the finding is remediated (2026-12-11)

The Product Owner answered the question the same day, in the words the record keeps: *"An Organization Admin must NOT
be allowed to create another organization. Organization creation is a platform-level responsibility."* It is recorded as
**`POB-29`** in `docs/decisions/AMSDP_POB-29_Platform_Level_Organization_Creation_Decision_Record_V1.0.md`. The finding
above is **preserved verbatim** — it is the record of what was found, and rewriting a finding after fixing it would
destroy the evidence that the fix was necessary.

What changed, in two lines:

| Layer | Before | After |
|---|---|---|
| `common/permissions.py` | `org.create` granted to `org_admin` (line 54) **and** `super_admin` (line 42) | `org_admin` no longer holds it; `super_admin` unchanged. No other role's grants touched |
| `organization/main.py` — row 22 | `Depends(require_permission("org.create"))` | `Depends(require_permission(PLATFORM_ADMIN))` — the platform capability itself, not the token that used to stand in for it |

**Why both layers and not just the grant.** Removing the grant alone would have left row 22 deciding on a capability that
a later matrix edit could hand back: the rule would hold only as long as nobody re-added a line. The route now asks for
`platform.admin`, which is the effective platform definition this report established in `F-1.2` (`PLATFORM_CAPABILITIES`,
read by `check()`, and the thing `AuthContext.is_super_admin` reads). Row 22 is therefore **class `C`, platform-decided**,
and it is the only route `POB-29` changed.

**Evidence, and its limits.** `backend/tests/test_org_create_authority.py` (new, database-free) reads the *mounted*
route's own `Depends(...)` and calls it with real `AuthContext` principals: the five tenant roles are refused with `403`,
`super_admin` is admitted, no tenant role holds `platform.admin` or `org.create`, a principal carrying every
`DELEGABLE_CAPABILITIES` grant is still refused, and a hypothetical role holding *only* `org.create` is refused — the last
one being the assertion that tells the new gate apart from the old. **18 assertions executed, 18 passed, 0 failed.** They
were executed outside `pytest` because the session hook refuses to start against the reserved `amsdp` (`GATE-TESTDB`,
§G.2) — the same code paths, without the harness. `organization/tests/test_organization.py` was updated to the new rule —
`test_create_org` (*201* for `org_admin`) is **inverted** into `test_the_platform_administrator_creates_an_org`, and a new
`test_an_org_admin_may_not_create_an_org` asserts the `403` *and* the absence of a row — but those two are **written and
UNEXECUTED** for the same gate. `backend/tests/test_role_coverage.py` now lists `org.create` among `org_admin`'s denied
capabilities (also unexecuted).

**Two things the remediation did *not* do, and does not hide.** (1) `frontend/lib/auth.js` still carries `org.create` in
its `org_admin` mirror, so `frontend/tests/permissions-mirror.test.mjs` now fails with `org_admin invents: org.create` —
the file is protected under the unmet `GATE-PROTECTED-FE` and carries another package's work, so the drift is reported and
left standing (open item `POB29-1`); no screen is affected, because `pages/orgs.js:21` already gates the create button on
`role === 'super_admin'` and nothing calls `can('org.create')`. (2) `org.create` now decides **no** route, so §E.2's count
of never-deciding tokens becomes **12** rather than 11; retiring the token is a separate decision (`POB29-3`).

**`F-1` is closed as a finding. `F-1.2` is not** — the platform plane is still defined three times, and the fix above
relies on the one definition that authorizes, which is the point.


**A correction to this report's own earlier draft, recorded because the record must be honest.** An earlier draft of
§C.2.1 asserted that *no* seeded role held `platform.admin` and treated the whole platform plane as broken under F-1.
Re-reading `permissions.py:38–52` refuted that: `super_admin` holds `*PLATFORM_CAPABILITIES` at line 40. The claim was
removed and F-1 was rewritten around `org.create`, which is the real overreach. **Methodological lesson:** a finding
stated from memory of a matrix is worth exactly as much as the line you can quote; the first version of F-1 would have
sent a remediation after nine routes that were already correct.

### F-1.2 — The platform plane is defined three times, and only one definition authorizes anything — **Medium**

| # | Definition | Where | Effective? |
|---|---|---|---|
| 1 | `PLATFORM_CAPABILITIES = ("platform.admin", "platform.cross_org")`, held by `super_admin` | `permissions.py:30–35`, granted at line 40 | **yes** — `check()` reads `PERMISSIONS` |
| 2 | `PLATFORM_ROLES` = `platform_admin`, `platform_ops`, `platform_support` with `platform.*`/`audit.read` | `permissions.py:183–201` | **no** — `check()` (line 241) never reads this dict |
| 3 | `PLATFORM_ROLES = ("super_admin",)` | `voice_pack_policy.py:67` | **yes** for the voice-pack and announcement-config membership tests (`announcement_config.py:319, 342`; `voice_packs.py:345`) |

The three agree on `super_admin` and disagree about whether a `platform_admin` role exists, so today's behaviour is
consistent **by agreement, not by construction**. A user whose token role is `platform_admin` would hold no capability
through `check()`, would fail `is_platform_admin` (`auth.py:309`), and would still pass the membership tests in the
voice-pack path — a shape that is safe today only because no such token has been observed, which this report cannot
assert because it did not read the database. `voice_pack_policy.py:6` imports `PLATFORM_ROLES` from `common.permissions`
### F-2 — The 20 `A!` routes, grouped by what they expose

Twenty routes carry no capability and are not covered by a written by-design decision. They are presented here in
groups, because a remediation is one decision per group, not twenty decisions.

#### F-2.1 — The staff directory is reachable by any authenticated user (row 6) — **Medium**

`GET /api/v1/staff/users/{user_id}` (`identity/routes.py:99`) depends on `get_current_user` — authentication only —
whereas its sibling list route (`routes.py:81`) requires `staff.read`. The handler does scope correctly: a foreign
organization is a non-disclosing 404 (`routes.py:114`), and a caller with a branch who is not an org administrator is
confined to their own branch (`routes.py:116`). What it **returns** is `StaffUserResponse` (`routes.py:633`):
`username`, `display_name`, `role`, `status`, `email`, `mobile`, `doctor_ids`.

- **Impact:** every authenticated role — including `assistant`, which holds no `staff.*` capability at all — can read any
  colleague's e-mail address and mobile number within its own branch. That is a directory-PII exposure between
  colleagues, not a cross-tenant one.
- **Not a 404 problem:** the non-disclosing-404 rule is implemented correctly here; this is a missing capability, not a
  leaking existence oracle.
- **The fix is not one decorator.** `staff.read` would cut off the caller's own profile if the frontend loads it through
  this route, so the correct shape is *self, or* `staff.read`. Which route the profile screen actually calls is a
  frontend question `WPA-1` is not authorised to answer (see `GATE-PROTECTED-FE`); `VS-01` must check it before changing
  the gate. `doctor` and `assistant` both lack `staff.read`, so a naive gate is a visible regression for two of six roles.

#### F-2.2 — The dashboard aggregates are readable by every role, by an undocumented design (rows 135, 136) — **Low** — **DECIDED 2026-12-13 by `POB-31`: class `S`**

`GET /api/v1/dashboard/today` (`dashboard.py:118`) and `/period` (`:228`) depend on `get_current_user` and enforce
**scope** instead of capability: `_scoped_branch` and `_doctor_ids` (`dashboard.py:104–145`) confine a doctor to their
own day, an assistant to the day of the doctors they are assigned to, and a branch-scoped caller to their branch —
including when the query names no branch. The docstring cites BR §7.4 and §7.5 for those two scopes.

- **Why it is still `A!`:** "every role sees its own scoped dashboard" is a real decision, but it lives in a docstring
  and in BR §7.4–7.5 — not in the capability matrix, where a reviewer would look. The inventory does not treat a
  docstring as the capability layer, or the `doctor-name-announcement-config` rows (§F-5) would have to be `S` too.
- **This is the one classification in the report a reviewer may legitimately overturn**, and the counter-argument is
  written here rather than hidden: if the owner confirms "the dashboard is deliberately ungated and scope-decided", rows
  135–136 move from `A!` to `S`, the `A!` total becomes 18 and the by-design total 11. **The inventory does not make
  that decision for the owner.** It records the reasoning so the reclassification is a documented act, not a silent
#### F-2.3 — Ten open scheduling reads, and the reason a naive gate would break booking — **High**

Rows **101, 102, 104, 105, 110, 111, 113, 116, 117, 118** all depend on `get_current_user`. They are, in order: the
organization's schedule list (`scheduling/main.py:312`), one schedule (`:342`), **available slots** (`:446`), a schedule's
sessions (`sessions.py:713`), a branch's sessions (`sessions.py:1030`), a doctor's sessions (`sessions.py:1064`), a
schedule's blocks (`blocks.py:244`), a schedule's change requests (`requests.py:353`), **the organization's change
requests** (`requests.py:380`) and a request's impact preview (`requests.py:444`).

What a caller in the lowest-privileged role can therefore enumerate without any capability: every doctor's timetable in
the organization, every block (including leave, which is personal data with a reason attached), and **every pending
schedule-change request in the organization** — including requests raised by colleagues. Tenant and branch scoping is
present (`TO`, `TO`+`QB`, `PB`, `TO`+row's org in §C.5), so this is intra-tenant, not cross-tenant.

**`schedule.read` exists and no route uses it (§E.2) — but it is held only by `doctor` (`permissions.py:126`).** That
single fact makes the obvious remediation wrong:

- A **receptionist** holds no `schedule.*` capability except `schedule.session.create`, yet the front-desk booking flow
  must read schedules and available slots (rows 101–105). Gating those rows on `schedule.read` without granting it to
  `receptionist` **breaks booking for the front desk**.
- The same applies to `assistant` if it books on a doctor's behalf through the UI.

So the correct remediation is two-part and must be done together: **grant `schedule.read` to `receptionist` (and decide
about `assistant`), then gate the ten reads on it.** Do the gate without the grant and the system stops taking bookings;
do the grant without the gate and nothing changes. This is exactly the class of change `VS-01` must not ship in halves,
and it is the reason this report refuses to recommend "add decorators" as a mechanical task.

#### F-2.4 — Branch reads are open, and the capability that exists for them is held by the wrong role — **Medium** — **REMEDIATED 2026-12-13 by `POB-30`**

Rows **27** (`GET /api/v1/orgs/{org_id}/branches`, `organization/main.py:355`) and **28** (`GET /api/v1/branches/{branch_id}`,
`main.py:392`) have no capability. Scoping is enforced per §C.2.2 (`PO`, `PB`), so no cross-tenant read is possible; any
authenticated user of the organization can list its branches and read any branch within it.

- **The capability already exists:** `branch.read` (`permissions.py:43, 73`) — and is held **only by `branch_admin`**.
- **`org_admin` does not hold it (`permissions.py:54–55`),** so gating rows 27–28 on `branch.read` would take branch
  reads away from the organization administrator, who has them today. That is the regression trap `O-E-2`'s neighbour in
  §E.4 warns about.
- **Every role needs a branch list.** `receptionist`, `doctor` and `assistant` hold `facility.read` but not `branch.read`;
  the branch switcher and the booking screens read branches.

There are therefore two coherent answers and no third: **(a)** declare rows 27–28 by-design open (`S`) because a branch
list is directory configuration, and stop pretending `branch.read` gates anything; or **(b)** grant `branch.read` to
`org_admin`, `receptionist`, `doctor` and `assistant`, then gate — which produces a gate that is true today and
meaningful tomorrow, for the price of four matrix lines. **`VS-01` should choose (b)** if the intent is a real
authorization layer, and (a) if it is not; what must not happen is a gate added without the grants, which would break the
#### F-2.5 — Three organization-configuration reads are open while all seven of their writes are gated (rows 37, 39, 41) — **Low**

`GET …/doctor-directory-config` (`doctor_directory_config.py:68`), `GET …/queue-calling-config`
(`queue_calling_config.py:69`) and `GET …/walk-in-config` (`walk_in_config.py:158`) require nothing. Their writes — rows
38, 40 and 42 — require `org.manage`, as do the other four configuration writes in §C.2.3. This is the 4-of-7 split
already recorded there: three configuration reads that no capability protects, four that are protected by
`org.read`/`facility.read`.

- **Zero-regression fix available today:** `facility.read` is held by **all six tenant roles** (`permissions.py:44, 61,
  73, 87, 123, 150`), so gating these three reads on it changes nothing for any existing user while making the
  authorization explicit and future-proof (a new role without `facility.read` would be excluded).
- **Impact if left:** the organization's display configuration — who appears in the doctor directory, what the queue
  calling screen says, whether walk-ins are accepted — is readable by any authenticated user of the tenant. It is
  configuration, not personal data, which is why this is **Low** rather than Medium.

#### F-2.6 — Two queue reads are open, and `queue.view` is a zero-regression gate (rows 150, 155) — **Low**

`GET /api/v1/queue` (`queuing/main.py:278`) and `GET /api/v1/queue/history` (`:808`) have no capability. `queue.view`
exists, is held by **all six tenant roles** (`permissions.py:51, 70, 80, 100, 126, 153`), and — as §E.2 records — decides
nothing except through the announcement-pack constant (`announcement_config.py:402`).

- **The live queue and its history** are operational data the whole clinic is meant to see, so the exposure is not the
  problem; the missing declaration is. Gating both rows on `queue.view` costs nothing today and states the intent.
- **The asymmetry is worth noting:** `GET /queue/displays` (row 163) is gated on `queue.display.manage`, i.e. the display
  *list* is administrative while the queue *contents* are not — the inverse of the usual read/write ordering, and
  evidence that the queue plane's capability boundary was decided route by route rather than by plane.

#### The two zero-regression gates, and the two that need a grant first

This table is the whole remediation cost for the `A!` set, in one place:

| Group | Rows | Candidate capability | Zero-regression? | Why |
|---|---|---|---|---|
| Facility/queue configuration reads | 37, 39, 41 | `facility.read` | **yes** — all six roles hold it | explicit without behaviour change |
| Queue reads | 150, 155 | `queue.view` | **yes** — all six roles hold it | explicit without behaviour change |
| Scheduling reads | 101–118 (10) | `schedule.read` | **no** — needs a grant to `receptionist` first | booking would break otherwise (`F-2.3`) |
| Branch reads | 27, 28 | `branch.read` | **no** — needs grants to four roles, or a by-design decision | branch switcher would break otherwise (`F-2.4`) |
| Staff user read | 6 | `staff.read` *or self* | **no** — needs a self-read allowance | own-profile screens (`F-2.1`) |
| Dashboard aggregates | 135, 136 | none — decision required | decision, not a gate | `F-2.2` |

### F-3 — `appointment.modify` covers seven distinct acts, and the code already knows they are distinct — **Medium**

One capability decides all of these:

| Row | Route | Act |
|---|---|---|
| 127 | `PATCH /appointments/{id}/status` | status change |
| 128 | `POST /appointments/{id}/cancel` | cancellation (with the late-cancellation sub-rule at `main.py:1720`) |
| 129 | `POST /appointments/{id}/reschedule` | reschedule |
| 131 | `POST /appointments/{id}/no-show` | no-show |
| 134 | `POST /appointments/{id}/transfer` | transfer between doctor/branch |
| 142 | `POST /appointments/{id}/tracking-token` | issue a patient tracking token |
| 143 | `POST /appointments/{id}/tracking-token/revoke` | revoke it |

`receptionist`, `branch_admin`, `org_admin` and `super_admin` hold it; `doctor` deliberately does not. Two observations:

- **The code's model is finer than the matrix's.** `appointment.cancel_late` and `appointment.overbook` exist as
  distinct names with distinct holders (§E.3) — but they are *additional* conditions layered inside the modify routes,
  and they are absent from `PERMISSIONS`. So the matrix cannot express "this role may reschedule but not transfer",
  although the runtime already expresses two finer distinctions.
- **Issuing a patient tracking token is a disclosure act** (row 142) and it shares a capability with a status change.
  If a role should be able to mark a no-show but not hand out a tracking link, the matrix cannot say so today.

This is **design granularity, not a missing gate**, and it is not a security defect on its own: an actor who may cancel
may as well reschedule. It is recorded because `VS-01` must decide whether capability granularity stops at the verb or at
the object, and because splitting it is cheap only if the split follows the existing receptionist grant — otherwise the
front desk loses work it can do today.

### F-4 — Namespace wildcards make future capabilities unwithholdable, and two routes depend on the wildcard *string* — **Medium**

`check()` (`permissions.py:241–245`) matches a capability if the role holds the exact string **or** a `<namespace>.*`
prefix of it. Two consequences, in opposite directions:

1. **A capability added later inside a wildcarded namespace cannot be withheld.** `org_admin` and `branch_admin` hold
   `doctor.*`, `schedule.*`, `appointment.*` and `queue.*`; `super_admin` holds all four plus `patient.*`. So if `VS-01`
   introduces `doctor.read` — the natural fix for the five open doctor reads in §F-5 — those roles satisfy it
   automatically and **there is no way to grant it to `receptionist` while withholding it from them.** That is usually
   what you want; it is worth stating, because it means a future capability is not a free design choice inside an
   existing namespace.
2. **Two routes depend on the wildcard string itself.** Rows 80 (`POST /doctors`) and 83 (`PATCH /doctors/{id}`) declare
   the literal capability `doctor.*`. Replacing the namespace with explicit `doctor.read`/`doctor.manage` — the
   decomposition a least-privilege review would ask for — **fails those two routes closed** until the decorators are
   rewritten, because a role holding `doctor.manage` does not hold the string `doctor.*`. A decomposition done in the
   matrix alone would silently disable doctor creation and update.

### F-5 — Seven routes whose missing capability is *documented intent*, which is not the same as a decision — **Low**

The `A-DOC` class (§C legend) is: authenticated, no capability anywhere, and the absence is a documented intent. Seven
routes qualify — the platform-default announcement lookups (rows 46, 49, §C.2.3) and the five doctor reads (rows 81, 82,
85, 87, 91, §C.4).

- **Rows 46 and 49** return the *effective* announcement configuration for a doctor name, which by design falls back to a
  platform default when the tenant has not set one (`doctor_name_announcement.py:261, 360`). Reading it is scoped `PO`
  and `PO`+`PB`, so a foreign organization is a non-disclosing 404. The absence of a capability here is genuinely benign:
  the payload is display configuration and its fallback is a documented platform default.
- **Rows 81, 82, 85, 87 and 91** are a directory read, a photograph, a speciality list and a branch list. They are needed
  by booking and worklist screens, which is why they are not gated on `doctor.manage`; but as §C.4 records, *"the screen
  needs it"* is not a capability decision either.

The finding is not that these routes are exploitable — the exposure is a doctor directory inside the caller's own tenant.
It is that **`A-DOC` is a documentation fallback, and a documentation fallback is not an authorization decision.** The
recommendation is a decision, either way, recorded in the matrix: introduce `doctor.read` for the five doctor reads
(cheap per `F-4`, and satisfied automatically by the three wildcard-holding roles), and add a one-line comment in
`permissions.py` beside rows 46–49 stating that the platform-default lookups are deliberately open. Leaving seven routes
classified as "documented" without a capability is how the next reader concludes the capability layer is complete when it
is not.

### F-6 — Eight writes take the organization from the request body; the pattern is correct today and structural — **Informational**

Rows **4, 22, 26, 73, 80, 100, 122, 133** are `BO` in the tenant column: the organization comes from the request body
rather than the token. Every one validates it against the authenticated principal before use — the pattern is explicit in
`create_branch` (`organization/main.py:331`, `require_org_access(data.organization_id)(auth)`), and a mismatch is a
non-disclosing 404, not a 403. §C.2.2 and §C.4 record the validating call for each row.

- **No current defect.** The `.clinerules` non-negotiable "the principal's org/branch is derived from the authenticated
  token, never trusted from the request body" is satisfied *by validation*, which is the only option for a create flow
  that must name its parent organization.
- **The structural risk is real and is the reason this is recorded:** `BO` is the only tenant source in the inventory
  that is not *derived* from the token, so it is the only one where a future route can be written without the validation
  call and still look correct. Row 22 is the proof — `POST /api/v1/orgs` cannot validate against a parent it is
  creating, and its gate is consequently the weakest in the platform plane (`F-1`).
### F-7 — The `A!` set, enumerated (20 routes), re-read from §C rather than recalled

Every row below was re-extracted from the §C tables in this document, so the list is derived from the file and not from a
working memory of it.

| # | Method · path | Source | Exposes | Finding |
|---|---|---|---|---|
| 6 | `GET /api/v1/staff/users/{user_id}` | `identity/routes.py:99` | colleague e-mail + mobile | `F-2.1` |
| 27 | `GET /api/v1/orgs/{org_id}/branches` | `organization/main.py:355` | branch directory | `F-2.4` |
| 28 | `GET /api/v1/branches/{branch_id}` | `organization/main.py:392` | branch detail | `F-2.4` |
| 37 | `GET …/doctor-directory-config` | `doctor_directory_config.py:68` | display configuration | `F-2.5` |
| 39 | `GET …/queue-calling-config` | `queue_calling_config.py:69` | display configuration | `F-2.5` |
| 41 | `GET …/walk-in-config` | `walk_in_config.py:158` | operating policy | `F-2.5` |
| 101 | `GET /api/v1/schedules` | `scheduling/main.py:312` | all doctors' timetables | `F-2.3` |
| 102 | `GET /api/v1/schedules/{schedule_id}` | `scheduling/main.py:342` | one timetable | `F-2.3` |
| 104 | `GET /api/v1/schedules/{schedule_id}/available-slots` | `scheduling/main.py:446` | availability grid | `F-2.3` |
| 105 | `GET /api/v1/schedules/{schedule_id}/sessions` | `scheduling/sessions.py:713` | sessions | `F-2.3` |
| 110 | `GET /api/v1/branches/{branch_id}/sessions` | `scheduling/sessions.py:1030` | a branch's sessions | `F-2.3` |
| 111 | `GET /api/v1/doctors/{doctor_id}/sessions` | `scheduling/sessions.py:1064` | a doctor's sessions | `F-2.3` |
| 113 | `GET /api/v1/schedules/{schedule_id}/blocks` | `scheduling/blocks.py:244` | leave + its reason | `F-2.3` |
| 116 | `GET /api/v1/schedules/{schedule_id}/requests` | `scheduling/requests.py:353` | change requests | `F-2.3` |
| 117 | `GET /api/v1/schedule-requests` | `scheduling/requests.py:380` | **all** change requests, org-wide | `F-2.3` |
| 118 | `GET /api/v1/schedule-requests/{request_id}/impact` | `scheduling/requests.py:444` | impact preview | `F-2.3` |
| 135 | `GET /api/v1/dashboard/today` | `appointment/dashboard.py:118` | scoped aggregate | `F-2.2` |
| 136 | `GET /api/v1/dashboard/period` | `appointment/dashboard.py:228` | scoped aggregate | `F-2.2` |
| 150 | `GET /api/v1/queue` | `queuing/main.py:278` | live queue | `F-2.6` |
| 155 | `GET /api/v1/queue/history` | `queuing/main.py:808` | queue history | `F-2.6` |

Three observations that fall out of writing the list down:

- **All twenty are reads.** No unprotected write is hiding behind the count: every other `W` row is gated on a capability,
  decided in-handler after authentication (§E.3), public by explicit design (login/refresh, §C.1), or self-service under
  `S` — row 2 (`POST /staff/session/branch`) is the only ungated write, and it may only **narrow** the caller's own token
  to a branch they can already access (§C.1). The deficiency is confined to **disclosure**, which is a materially better
  position than the bare number 20 suggests and should be stated plainly rather than left for the reader to infer.
- **Ten of the twenty are one plane** (`scheduling`), and they share one missing capability decision (`schedule.read`),
  so the fix is one decision plus one grant (`F-2.3`).
- **Four of the twenty can be closed with zero behaviour change** (rows 37, 39, 41 on `facility.read`; 150, 155 on
  `queue.view`), leaving sixteen that need a decision before a gate.

### F-8 — Severity summary

| Severity | Findings | Rows affected | Status after `POB-29` |
|---|---|---|---|
| **High** | `F-1` (tenant admin can provision unbounded organizations) | 22 | **REMEDIATED** 2026-12-11 — `POB-29`; §F.1 status update |
| **High** | `F-2.3` (ten open scheduling reads, incl. org-wide change requests and leave reasons) | 101–118 (10) |
| **Medium** | `F-2.1` staff directory PII · `F-2.4` branch reads · `F-3` modify granularity · `F-4` wildcard traps | 6, 27, 28, 127–143 |
| **Low** | `F-2.2` dashboards · `F-2.5` config reads · `F-2.6` queue reads · `F-5` `A-DOC` fallbacks | 135, 136, 37, 39, 41, 150, 155, 46, 49, 81, 82, 85, 87, 91 |
| **Informational** | `F-6` body-organization pattern · `F-1.2` triple platform definition | 4, 22, 26, 73, 80, 100, 122, 133 |

Two High findings, neither a cross-tenant breach: `F-1` over-provisions organizations it cannot then read, and `F-2.3`
exposes intra-tenant data with correct tenant scoping throughout. **That distinction matters for `VS-01`'s priority** — a
reviewer who reads "High" as "tenant isolation is broken" would be wrong, and this report says so before it is asked.
**Both High findings have since been remediated** — `F-1` by `POB-29` (2026-12-11, §F.1 status update) and `F-2.3` on
2026-12-13 (§F.9) — so no High finding in this table is open. The table above is the severity picture as it stood at
inventory time and is kept that way; §F.9 is the current state.

---

### F-9 — Status update of 13 December 2026: every `A!` row closed, the last four by Product Owner decision

This section is added, not substituted: every finding above stands as written on the day it was read. It records what has
since changed in the code, so the inventory is not read as a current picture of the route surface when it is not.

| Finding | State at 2026-12-13 | Where it changed |
|---|---|---|
| `F-1` | **REMEDIATED** 2026-12-11 (`POB-29`) | `organization/main.py` (gate on `platform.admin`); `common/permissions.py` (`org.create` removed from `org_admin`) — §F.1 status update |
| `F-2.3` (rows 101–118, ten reads) | **REMEDIATED 2026-12-13, in one piece as §H.3 required** | `schedule.read` granted to `receptionist` (`common/permissions.py`) **and** the ten reads gated on it (`scheduling/main.py`, `sessions.py`, `blocks.py`, `requests.py`). `assistant` is deliberately excluded — no `appointment.create`, no session authoring — and the exclusion is pinned by `tests/test_schedule_read_authorization.py` (36 tests) |
| `F-2.5` (rows 37, 39, 41) | **REMEDIATED 2026-12-13** — declaration only, zero regression | `organization/{doctor_directory_config,queue_calling_config,walk_in_config}.py` now declare `facility.read`, held by all six tenant roles; the writes keep `org.manage` |
| `F-2.6` (rows 150, 155) | **REMEDIATED 2026-12-13** — declaration only, zero regression | `queuing/main.py` declares `queue.view` on both reads, held by all six tenant roles |
| `F-2.4` (rows 27, 28) | **REMEDIATED 2026-12-13** — four grants **and** two gates, as one change (`POB-30`) | `branch.read` granted to `org_admin`, `receptionist`, `doctor` and `assistant` (`common/permissions.py`), and both reads gated on it (`organization/main.py` `list_branches`, `get_branch`). `require_org_access` stays in each handler and is asserted to stay; `GET /me/branches` is deliberately **not** one of the two rows and still declares no capability. **One correction to this section's own earlier text:** `branch.read` was held by `super_admin` and `branch_admin`, not by `branch_admin` alone. `tests/test_branch_read_authorization.py` (47 tests) |
| `F-2.1` (row 6) | **REMEDIATED 2026-12-13** — *self, or* `staff.read` | The frontend question this finding left open was answered first: **no page calls** `GET /staff/users/{id}` (only `pages/staff.js` calls the staff API, and only its list, capability and write routes). So the gate is closed *and* zero-regression. The dependency is new — `common/auth.require_self_or_permission` — and decides "self" from the path parameter against the token's `sub`, before the handler looks the row up, so the route is not an existence oracle. `tests/test_staff_read_authorization.py` (28 tests) |
| `F-5` (rows 46, 49, 81, 82, 85, 87, 91) | **DECIDED 2026-12-13** — five became a capability, two became a recorded decision | The five doctor reads declare `doctor.read` (`doctor/main.py`, `doctor/profile.py`) and the grant ships with them: this finding's claim that the wildcard holders cover it is **wrong for three of six roles** — `doctor` holds no `doctor.*`, and `receptionist`/`assistant` hold none either, so all three were granted. Rows 46 and 49 are recorded as deliberately open in `common.permissions.OPEN_BY_DECISION`, with the reason beside them. `tests/test_doctor_read_authorization.py` (42 tests) |
| `F-2.2` (rows 135–136) | **DECIDED 2026-12-13** — class `S`, no capability introduced (`POB-31`) | The Product Owner confirmed the design §F.2.2 described: "every role sees its own scoped dashboard" **is** the decision, and the boundary is what the answer may contain, which the token-derived scope decides. No production route changed; the classification is recorded in `common.permissions.SCOPE_DECIDED_READS` beside `OPEN_BY_DECISION`, and `tests/test_dashboard_scope_classification.py` (24 tests) pins it — including that no `dashboard.*` capability exists for any role, that both handlers still apply both scope helpers, and that `/dashboard/audit` in the same module stays gated on `audit.read` |
| `F-3`, `F-4`, `F-6`, `F-1.2` | **OPEN — structural, unchanged** | Design decisions to record before code moves (§H.3 item 7) |

**Effect on the `A!` count:** 20 → **5** (§1A) → **4** (`F-2.1` closed row 6 on 2026-12-13) → **0** (this update). `F-2.3`
closed ten rows (101, 102, 104, 105, 110, 111, 113, 116, 117, 118), `F-2.5` closed three (37, 39, 41), `F-2.6` closed two
(150, 155), `F-2.1` closed one (6), `F-2.4` closed two (27, 28) and `F-2.2` reclassified two (135, 136) as `S` on the
Product Owner's confirmation. **All twenty are accounted for, and every one of the four that waited on a decision now has
one** (`POB-30`, `POB-31`, both 2026-12-13).
The separate `A-DOC` class is now empty: `F-5`'s seven rows are five capability declarations and two recorded opens.
`WPA-1`'s central estimate — that most of the remediation was "one decision plus one grant" rather than new machinery — held
for every finding closed here, with two corrections worth keeping: **`F-5` was not a documentation-only fix** (declaring
`doctor.read` required three grants the matrix did not have, or the front desk and the worklist stop reading the
directory), and **`F-2.4` was the same shape in the branch namespace** (`branch.read` existed but four of the six tenant
roles lacked it, including the tenant administrator).

**What reaching zero does *not* mean.** `A!` counts routes that name no capability and are not recorded as a decision; it
was never a count of every authorization question. `F-3` (one capability covering seven distinct acts), `F-4` (namespace
wildcards), `F-6` (the body-organization pattern) and `F-1.2` (three definitions of "platform") are **still open and still
structural**, and none of them is closed by a zero in that column. `WPA-1`'s §E.2 list of capabilities that decide nothing
also shrinks rather than empties: `branch.read` now decides two routes.

**Verification state, stated as §7 of `.clinerules` requires:** every remediation here is `IMPLEMENTED` and `TESTED`
(backend suites and the frontend mirror, figures in the VS-01 evidence report §3.1–§3.3). None is **`VERIFIED`** — no
authenticated request against a deployed instance was made and no browser was driven. `GATE-TESTDB`, unmet when this
report was written, has since passed, which is what made the route-level tests possible at all.

---

## §G — Limits of this inventory

### G.1 What was examined, and how

- **Static reading of the code**, not a running system: route decorators and handler bodies in the nine backend services,
  plus `backend/common/permissions.py` (the whole capability matrix and the matching rule).
- **The live route surface was enumerated** from each service's `openapi.json` on ports 8110–8117 and reconciled with the
  static route list: **171 static definitions, 168 live operations**, and the 3-route difference is named
  (`§B.4` — the two `include_in_schema=False` health probes plus `backend/app`'s `GET /`). All **171 are classified**
  (§C.1–§C.9 subtotals, §C.10 cross-check). This is the one place where the document is corroborated by a runtime
  artefact rather than by reading.
- **No database was queried, no authenticated request was sent, no browser was driven.** Nothing in this report is
  runtime-verified against a live authorization decision.

### G.2 Gates that remain unmet, and exactly what they cost this report

| Gate | State | What it blocks |
|---|---|---|
| `GATE-TESTDB` | **UNMET** — §13.5 of `.clinerules`; a dedicated test database requires separate owner approval | No test can be written or run that asserts "role X receives 403/404 on route Y". Every 403/404 statement here is read from the decorator and the scope helper, not observed. |
| `GATE-PROTECTED-FE` | **UNMET** | Which frontend screen calls which route is not established, so the **regression** consequences in `F-2.1`, `F-2.3` and `F-2.4` are static inference (role → capability → screen need), not observed UI behaviour. Those three findings say so in their own text. |

Both gates are recorded as unmet rather than worked around. The consequence is stated in the evidence-standard terms of
`.clinerules` §7: this document is **IMPLEMENTED-level evidence about the code** and **not TESTED or VERIFIED evidence
about behaviour**. The 171-route classification is complete; the *effect* of each gate at runtime is not proven here.

### G.3 Deliberately out of scope

- **Staff-level capability grants** (`StaffCapabilityGrant`, resolved by `check_granted`, `permissions.py:247–257`). A
  grant can only *add* to a role, so it never makes a gated route more permissive for a role that lacks the capability —
  but it does mean an individual user can exceed their role. Which users hold which grants is data, not code, and was not
  read.
- **Token contents and JWT claim mapping** beyond `auth.organization_id` / `auth.branch_id`, which is all the tenant
  column needs.
- **Audit-row correctness** — whether each denial is recorded, whether payloads are redacted — belongs to the audit
  review, not to route inventory. §E.3 notes where denials are decided in-handler precisely because those are the routes
  that write `*.denied` rows.
- **Performance, rate limiting, pagination and N+1 behaviour.**
- **Frontend route protection.** The UI is not a safety boundary (`.clinerules` §3) and was not audited as one.

### G.4 Carried open items (unchanged by this report)

`Q-A`, `Q-O`, `Q-S` remain open questions for the owner; `R-P28-1` remains a residual; `D-P28-6` (1,720 of 1,749 staff
records lack a usable mobile number) remains a data-quality item outside authorization. None of them is resolved,
reclassified or downplayed here.

---

## §H — Completion statement and hand-off to `VS-01`

### H.1 The seven authorisations of `POB-28` §C.1, and where each is discharged

| `POB-28` §C.1 requirement | Discharged at |
|---|---|
| 1 · inventory all relevant API routes and handlers | §B.4 (171 definitions, 168 live operations, 3 named differences), §C.1–§C.10 (all 171 rows with their source line) |
| 2 · identify read/write behaviour and tenant scope for each | the `R/W` and `Tenant` columns on every row, §B.3 (codes), §D.1 (read/write distribution), §D.2 (tenant-source distribution) |
| 3 · map routes to required capabilities and authorization checks | the deciding-capability column, §E.1 (32 names decide 133 rows), §E.2 (11 granted names decide nothing), §E.3 (5 wildcard-only names), §E.4 (role by role) |
| 4 · identify platform-plane versus tenant-plane routes | §C.2.1 (the nine `platform.*` routes) and `F-1.2` (the plane is defined three times, and only one definition authorizes anything) |
| 5 · identify tenant-context sources and potential cross-tenant exposure | §B.3 tenant-source legend, §D.2, and the tenant column on every row. **No cross-tenant exposure was found** — every foreign-org/branch path is a non-disclosing 404, and `F-6` records the only non-derived source (`BO`) and why it is validated |
| 6 · identify missing, duplicate or inconsistent authorization coverage | §F in full — 20 `A!` rows (`F-7`), 7 `A-DOC` rows (`F-5`), the undeciding capabilities (§E.2, `F-2.3`, `F-2.4`), the triple platform definition (`F-1.2`), wildcard traps (`F-4`), granularity (`F-3`) |
| 7 · produce the route inventory and evidence required by `VS-01` | this document, plus the gate statement in §G.2 |

**Nothing in `POB-28` §C.1 was left undone, and nothing outside the read-only boundary of §C.3 was done.**

### H.2 What `WPA-1` changed in the system

**Nothing in the system.** No application code, frontend file, schema, migration, seed, data row, credential, container or
deployment was modified. The only files written are under `docs/`: this report, Addendum C of the `VS-01` report, the
findings reference in the `POB-28` record, and the Docs Index revision that registers them.

### H.3 The hand-off: what `VS-01` should do first, in this order

The order matters. Three of these fixes **break working screens** if done in the wrong order (`F-2.1`, `F-2.3`, `F-2.4`),
and one **silently disables doctor writes** if done in the matrix alone (`F-4`).

1. ~~**`F-1`** — decide whether a tenant administrator may create organizations.~~ **DISCHARGED 2026-12-11** — the Product
   Owner decided (`POB-29`): organization creation is a platform responsibility. The route now decides on `platform.admin`
   and `org_admin` no longer holds `org.create`; see §F.1's status update for the change and its evidence. It is kept in
   the list rather than deleted so the order of work stays comparable with the order it was issued in.
2. **`F-2.3`** — grant `schedule.read` to `receptionist` **and then** gate the ten scheduling reads on it, as one change.
3. ~~**`F-2.4`** — either grant `branch.read` to the four roles that need it and gate rows 27/28, or record them as
   by-design.~~ **DISCHARGED 2026-12-13** — the Product Owner decided (`POB-30`): grant and gate, as one change. Four
   grants, two gates, scopes preserved; `tests/test_branch_read_authorization.py`. See §F.9.
4. **`F-2.1`** — staff user read: *self, or* `staff.read`, after establishing which route the profile screen calls.
5. **`F-2.5`, `F-2.6`** — the two zero-regression gates (`facility.read`, `queue.view`); make the declarations explicit.
6. ~~**`F-2.2`, `F-5`** — the two decisions that are documentation, not code: the dashboards, and the `A-DOC` fallbacks.~~
   **DISCHARGED 2026-12-13** — `F-5` was *not* documentation-only in the end (`doctor.read` needed three grants), and
   `F-2.2` was decided as class `S` (`POB-31`) with the classification recorded in `SCOPE_DECIDED_READS` rather than in a
   docstring. See §F.9.
7. **`F-3`, `F-4`, `F-6`, `F-1.2`** — structural; each is a design decision to record before any code moves.

**None of these may be claimed as verified until `GATE-TESTDB` passes.** Every one is a behaviour change observable only by
an authenticated request as a specific role, which is exactly what `GATE-TESTDB` gates (§G.2).

### H.4 What remains open, and who owns it

| Item | Owner | State |
|---|---|---|
| `F-1` (tenant admin provisions organizations) | `VS-01` | **REMEDIATED 2026-12-11 — `POB-29`** (`organization/main.py` route gate + `permissions.py` grant); the database-backed and mirror assertions it touches are blocked (`POB29-1`, `POB29-2`) |
| The `F-2` … `F-6` remedies (20 `A!` rows, 7 `A-DOC` rows, the platform plane) | `VS-01` / `WPA-2`+ | **CLOSED 2026-12-13** — the twenty `A!` rows are capability-gated or recorded as decisions (`F-2.1`, `F-2.2`, `F-2.3`, `F-2.4`, `F-2.5`, `F-2.6`), the `A-DOC` class is empty (`F-5`), and each change carries its own report. **`F-3`, `F-4`, `F-6` and `F-1.2` remain open** as structural design decisions. See §F.9 |
| `GATE-TESTDB` | Product Owner | **UNMET** on purpose (§13.5) — needs its own approved plan |
| `GATE-PROTECTED-FE` | Product Owner | **UNMET** — the three regression caveats remain inference until it exists |
| `Q-A` (SMS provider) · `Q-O` (email field) · `Q-S` (OTP policy) | Product Owner | **OPEN**, untouched |
| `R-P28-1` (ambiguous mobile at sign-in) | Product Owner | **OPEN** |
| `D-P28-6` (1,720 of 1,749 staff accounts without a usable mobile) | Product Owner | **OPEN — data act, needs separate approval** |
| `O-E-1` (`symptom.manage` granted, no route uses it) · `O-E-2` (a queue write gated on an appointment capability) · `O-C4-1` (wildcard reading, corrected) | `VS-01` | observations, not defects |

### H.5 Governance and skill compliance (`.clinerules` §6)

- **Domains applied (§4 routing):** authentication/RBAC → `saas-auth-and-authorisation.md` (adapted), Business Rules §7–8,
  `backend/common/permissions.py`; multi-tenant data → `saas-multitenant-data.md` (adapted), Business Rules §4–6, the scope
  helpers; backend API surface → `saas-application-security.md` (adapted), Business Rules II–X; documentation → §11
  placement and §12 reading, with the Docs Index read before planning and updated in the same task.
- **Skills:** **none installed** (`.clinerules` §5 states this explicitly). None was used and **none is claimed**; the
  governance documents above were the substitute, and this section says so instead of implying a skill was applied.
- **Non-negotiables honoured (§3):** no secret, token or credential read, printed or stored; no audit row read, written or
  rewritten; `organization_id` treated as the only tenant key; cross-tenant paths examined for fail-closed 404 behaviour and
  none found leaking; no UI element credited with authorization; nothing deleted; no schema change, so no migration owed;
  and no capability, test, gate or verification claimed that was not actually performed.
- **Evidence standard (§7):** route **totals** are `VERIFIED` (two independent artefacts); every classification is
  `IMPLEMENTED`-level evidence about code; **no behaviour claim in this document is `TESTED` or `VERIFIED`**, because
  `GATE-TESTDB` and `GATE-PROTECTED-FE` are unmet. This document is **not** `ACCEPTED` — acceptance is the Product Owner's.
- **Where written:** `docs/implementation/AMSDP_WPA-1_Route_and_Capability_Inventory_and_Completion_Report_V1.0.md`, a new
  file — no migration, so no manifest entry. Registered in `docs/governance/AMSDP_Docs_Index_V1.0.md` in the same-task
  revision block, and cross-referenced by Addendum C of the `VS-01` report.

### H.6 Completion statement

`WPA-1` is **complete against its authority**: 171 of 171 route definitions inventoried and classified, the totals
reconciled against the live runtime, the capability matrix measured against actual route usage, twelve findings recorded
with severities and remediation costs, and the two unmet gates reported as unmet rather than worked around.

It is **not** a claim that the authorization layer is correct. It is a claim about **where the layer is absent**, which is
the only claim an inventory can make — and the useful part of it is that **two of the gaps close with a grant on a
capability that already exists** (`schedule.read`, `branch.read`), **two close with no behaviour change at all**
(`facility.read`, `queue.view`), and the rest are decisions that can now be taken in the order §H.3 gives instead of being
discovered one 403 at a time.
