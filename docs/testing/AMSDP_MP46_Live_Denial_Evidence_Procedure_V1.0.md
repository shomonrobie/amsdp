# AMSDP — MP-46 Live Denial Evidence: Controlled Demo-Host Procedure v1.0

**Status:** procedure **prepared, reviewed from source, NOT EXECUTED.** No denial was produced against any
deployed environment in this task, and no audit row was written or read. Live verification of MP-46 remains
**PENDING — awaiting the Product Owner's D-10 approval and an authorised demo host**.

**Date:** 2026-11-28 · **Wave:** 4, work package **W4.5** · **Package:** **MP-46** (denial audit evidence),
closing the programme's **D-10** decision raised in
`docs/testing/AMSDP_Ubuntu_Demo_Browser_Verification_Report_V1.0.md` §7.2.

---

## 1. What MP-46 asks for, and what is already true

`docs/implementation/AMSDP_Remaining_Features_Audit_and_Implementation_Roadmap_V1.0.md` defines MP-46 as
*read-only enforcement plus denial accounting*: a refused display-management request must leave **one**
readable audit row that names the **actor**, the **capability** that was missing, and the **target** — and the
generic `request.denied` machinery must not add a second row for the same refusal.

Read from the source in this window, the implementation is in place:

| Piece | Where | What it guarantees |
|---|---|---|
| Domain row | `backend/queuing/displays.py` (`DENIED_ACTION = "queue.display.denied"`) | Writes `action`, `target_type="queue_display"`, `target_id` (the resolved display id, or the id asked for when nothing resolved), and `after.capability = "queue.display.manage"`, attributed to the **caller's** org/branch |
| Marker | `common.denial_audit.DOMAIN_DENIAL_HEADER` (`x-amsdp-denial-audit`) | Set **only after the domain row commits**; the middleware strips it before the response leaves the service and skips the generic row |
| Generic row | `common/denial_audit.DenialAuditMiddleware` | Records `403`, `404`, `422` once each; logs `401` instead of storing it (no verified tenant exists) |
| Non-disclosing 404 | `displays.py` | A cross-tenant or missing id both raise `404 "not found"` — no distinguishing field |

What has **never** happened is the last step: producing those rows on a deployed instance and reading them back
through the audit API. `AMSDP_Ubuntu_Demo_Browser_Verification_Report_V1.0.md` measured `queue.display.denied`
rows = **0** on that host, and recorded the reason (the deployed backend predates the commit that added it).

## 2. What this window contributed (so the live run needs no new code)

| Contribution | Evidence |
|---|---|
| `backend/tests/test_denial_audit_contract.py` — **18 DB-free tests** pinning row count, row fields, the no-duplicate invariant, the no-credential/no-PII discipline and the forged-token exclusion | `18 passed` (`var/w45_denial_contract.txt`) |
| Negative control 1: `and not domain_recorded["flag"]` removed from the middleware | `1 failed, 17 passed` (`var/w45_mutation1.txt`) — the duplicate-row guard is load-bearing |
| Negative control 2: path redaction disabled in `safe_path` | `1 failed, 17 passed` (`var/w45_mutation2.txt`) — the redaction guard is load-bearing |
| `backend/common/denial_audit.py` restored byte-identically after both mutations | SHA-256 `8F7C68470662D6FC2E9776EC19986CC0AAAB7B71195FE713D3B5D360DE9DA770`, **identical to the pre-mutation backup** `var/denial_audit.orig.py`; `18 passed` on the restored file; `git status` shows the file unmodified |
| This procedure | this document |

The 18 tests are a **contract** on `denial_record` and `DenialAuditMiddleware`. They do not touch PostgreSQL, so
they hold on this host while **B-5** keeps `tests/test_denial_audit.py` and `tests/test_display_admin.py`
(persistence half) BLOCKED. Nothing in this window proves a row was committed.


---

## 3. Preconditions (each one a stop condition if false)

| # | Precondition | How to confirm without changing anything |
|---|---|---|
| P1 | The deployed backend contains `ffc3346` (the commit that added `queue.display.denied`) | `GET :3100/api/v1/audit/organization/demo-org-001` on a **seeded** refusal (§4.4), or the absence of `after.capability` becomes finding **F2** |
| P2 | Frontend entry point is **3100** and every call below travels through its rewrites — `frontend/next.config.js` line 7 (`/api/v1/staff`), line 46 (`/api/v1/queue`), line 65 (`/api/v1/audit`) | read from `frontend/next.config.js` in this window |
| P3 | Two accounts exist **in `demo-org-001`**: a **`receptionist`** (holds no `queue.display.manage` — its queue capabilities are exactly `queue.view`, `queue.reorder`, `queue.checkin`, `queue.manage`, `queue.recover`, `queue.reposition`, none of which covers display administration) and an **`org_admin`** (holds `queue.*`, which resolves `queue.display.manage`, and `audit.read`) | `backend/common/permissions.py` role matrix and `GET :3100/api/v1/staff/validate` per token, both read in this window |
| P4 | A display with code `cardio` exists in `demo-br-001` | `GET :3100/api/v1/queue/display/demo-org-001/demo-br-001` returns a body naming it |
| P5 | **Written authorisation for D-10** covering exactly two `PATCH` attempts (Action A and Action B); a third (B2, §4.3) only if separately authorised | this document is not authorisation; the Product Owner's approval is |
| P6 | The `queue.display.denied` count is recorded **before** the run | `GET :3100/api/v1/audit/organization/demo-org-001` (the `audit.read` read the §4.4 read-back also uses — *not* the per-target `/api/v1/audit/{target_id}`, which matches `target_id` and would return nothing here), filtered to `action -eq 'queue.display.denied'` → count it and keep the number |

Credentials are read from `docs/demo/AMSDP_Demo_Credentials_V1.0.md` and kept **in the shell session only**.
No password, token or Authorization header may be copied into the evidence record, a log, a commit message or a
report (`.clinerules` §3).

## 4. The procedure

Run in the order given; **stop at the first result that does not match §5** and record it as a finding rather
than retrying with different inputs.

### 4.1 Session (two tokens, never printed)

```powershell
# 3100 is the declared entry point; the login route is reached through its rewrite.
$base = "http://<demo-host>:3100"
$recToken = (Invoke-RestMethod -Method Post "$base/api/v1/staff/login" `
             -ContentType 'application/json' `
             -Body (@{ username = '<receptionist>'; password = $env:AMSDP_REC_PASSWORD } | ConvertTo-Json)).access_token
$admToken = (Invoke-RestMethod -Method Post "$base/api/v1/staff/login" `
             -ContentType 'application/json' `
             -Body (@{ username = '<org_admin>'; password = $env:AMSDP_ADM_PASSWORD } | ConvertTo-Json)).access_token
$rec = @{ Authorization = "Bearer $recToken" }
$adm = @{ Authorization = "Bearer $admToken" }
```

Passwords come from environment variables, never from the command line and never from a file in the repo.

### 4.2 Action A — a refusal inside the route (403, capability) = "insufficient permissions" before any lookup

The display id is resolved **by an account that may list displays** (`org_admin`), then the write is attempted by
the account that lacks the capability (`receptionist`). This keeps the refusal about the capability rather than
about a guessed id.

```powershell
# The list route needs `queue.display.manage` and answers an object, not an array:
# { branch_id, can_manage, displays: [...] } — and an org-level admin must name the branch.
$resp = Invoke-RestMethod "$base/api/v1/queue/displays?branch_id=demo-br-001" -Headers $adm
$pick = @($resp.displays | Where-Object { $_.code -eq 'cardio' -and $_.organization_id -eq 'demo-org-001' })
if ($pick.Count -ne 1) { "STOP: expected exactly one 'cardio' display, found $($pick.Count) - P4 unmet"; return }
$dispId = $pick[0].id
"resolved display id length: " + $dispId.Length      # the id itself stays out of the record
try {
  Invoke-WebRequest -Method Patch "$base/api/v1/queue/displays/$dispId" `
    -Headers $rec -ContentType 'application/json' -Body '{"show_room": false}' -ErrorAction Stop
  "UNEXPECTED SUCCESS - stop, this is a security finding (F1)"
} catch {
  "A status: " + [int]$_.Exception.Response.StatusCode
  "A marker header present: " + ($_.Exception.Response.Headers.Keys -contains 'x-amsdp-denial-audit')
  "A body:   " + (New-Object IO.StreamReader($_.Exception.Response.GetResponseStream())).ReadToEnd()
}
```

`backend/queuing/displays.py::_require_manage` runs **before** the tenant-scoped lookup, so the receptionist's
refusal is `403 "insufficient permissions"` whether or not the display exists — the id cannot be used as an oracle.
The front end also hides the control from that role; this call is what proves the server refuses it anyway, since a
hidden button is not authorization.

### 4.3 Action B — a display id that does not exist (404, non-disclosing)

This one **must** use the `org_admin` token: `_require_manage` would stop a receptionist at 403 long before the
lookup, so a missing-id probe from that account would prove nothing about non-disclosure.

```powershell
$missing = "00000000-0000-4000-8000-000000000000"   # syntactically valid, non-existent
try {
  Invoke-WebRequest -Method Patch "$base/api/v1/queue/displays/$missing" `
    -Headers $adm -ContentType 'application/json' -Body '{"show_room": false}' -ErrorAction Stop
  "UNEXPECTED SUCCESS - stop, this is a security finding (F1b)"
} catch {
  $bodyB = (New-Object IO.StreamReader($_.Exception.Response.GetResponseStream())).ReadToEnd()
  "B status: " + [int]$_.Exception.Response.StatusCode
  "B body:   " + $bodyB
}
```

Expect `404 "not found"`. **B2 (optional, only if separately authorised):** repeat with a display id belonging to
another organisation. Its body must equal `$bodyB` **byte for byte**; a differing message is an existence oracle
and finding **F4**. The query is tenant-scoped and the branch gate is `branch_accessible(auth, display.branch_id)`, so
an identical body is the designed outcome, not a coincidence — a differing message would mean the miss is being
classified before the scope check.

### 4.4 Read-back — the evidence that matters

```powershell
$after = Invoke-RestMethod "$base/api/v1/audit/organization/demo-org-001" -Headers $adm
$rows  = $after | Where-Object { $_.action -eq 'queue.display.denied' }
"queue.display.denied rows now: " + @($rows).Count
$rows | Select-Object timestamp, target_type, actor_id, actor_role, reason, after | Format-List
$generic = $after | Where-Object { $_.action -eq 'request.denied' -and $_.target_id -like '*queue/displays*' }
"generic rows for the display route: " + @($generic).Count
```

`GET /api/v1/audit/organization/{org_id}` applies branch scoping from the token (`backend/audit/main.py`,
`_apply_branch_scope`) and needs `audit.read`, which is why the `org_admin` token does the reading. The per-target
form `GET /api/v1/audit/{target_id}?action=queue.display.denied` exists too, but it would require the display id in
the command line; the organization read keeps it out.

**Why the read-back is done as `org_admin`.** `_apply_branch_scope` returns the query **unfiltered** for
`is_org_admin` / `is_super_admin` and only narrows a branch-bound reader to its own `branch_id`. Action A's row is
written on the **receptionist's** branch, so a branch-bound reader could legitimately see fewer than two rows while
both exist. Read back with the org-level account, and never conclude **F5** from a branch-scoped read.

`after.capability` must read `queue.display.manage` on both new rows. If the deployed build predates that field,
its absence is finding **F2**, not a pass.

## 5. Expected results, and the finding each deviation raises

| Observation | Pass criterion | Deviation is |
|---|---|---|
| A status | `403` | **F1** — the capability was not enforced server-side |
| A response headers | no `x-amsdp-denial-audit` header | **F3** — internal marker leaked to the client |
| B status | `404` | **F1b** — the miss disclosed more than a miss should |
| B body | identical to a cross-tenant miss | **F4** — existence oracle |
| `queue.display.denied` rows after the run | **exactly 2** more than the P6 count, one per refusal | **F5** — zero rows (unrecorded denial) or three rows (double recording) |
| Each row's `after.capability` | `queue.display.manage` | **F2** — the deployed build predates `ffc3346` |
| Each row's `target_id` | A → the resolved `cardio` display id; B → the zero id that was asked for | **F6** — the target cannot be identified from the trail |
| Each row's `actor_id` / `actor_role` | A → the **receptionist**; B → the **org_admin**; never the reader | **F7** — attribution wrong |
| A and B `reason` / `after.status` | A → `insufficient permissions` / 403; B → `display not found` / 404 | **F6b** — the two refusal classes cannot be told apart |
| Each row's `organization_id` / `branch_id` | `demo-org-001` on both; each `branch_id` equal to **that actor's own branch** (A → the receptionist's, B → the org_admin's) | **F7b** — cross-tenant or wrong-branch attribution |
| Generic `request.denied` rows for `PATCH …/queue/displays/…` | **0** | **F5b** — the duplicate MP-46 exists to prevent |
| Any credential, token, password or patient identifier inside a row | **absent** | **F8** — a safety defect; escalate immediately |
| Display, queue, patient or staff row changed | **none** (both attempts were refused) | **F9** — the refusal modified state |
| Total `audit_events` for the organisation | +2, append-only; nothing deleted or rewritten | **F10** — trail integrity |

## 6. Abort and rollback

- **Nothing to undo in product state:** both actions are refused, so no display row changes.
- **Two audit rows are written.** They are append-only. Do **not** delete, truncate or rewrite them to restore a
  clean count — `.clinerules` §3 forbids it, and a denial that was erased is worse than a denial that was logged.
  Record the new count in the evidence instead.
- **Stop immediately** if F1, F1b, F8, F9 or F10 appears: the run has found a security or integrity defect, and
  further attempts would only add rows. Escalate with the evidence already collected.
- If the login for either account fails, stop: a partially authenticated run cannot attribute a denial, and its
  rows would be unattributable by design (401 is log-only).

## 7. Evidence record — what the run must leave behind

Write the result to `docs/testing/AMSDP_MP46_Live_Denial_Evidence_Record_V1.0.md` (a new file; do not edit this
procedure), containing:

1. Host, date/time (UTC), deployed backend commit and frontend commit.
2. The P6 count before the run, and the count after.
3. For each of A and B: status, and the **redacted** response body (no token, no cookie, no patient data).
4. The two `queue.display.denied` rows as returned by the audit API, with `after.capability` visible.
5. The generic-row count (**must be 0**).
6. A verdict line: `VERIFIED` only if every row of §5 is satisfied; otherwise the finding code(s).
7. A statement of what was **not** done: nothing deleted, no other tenant touched, no schema change.

Acceptance in the evidence standard (`.clinerules` §7) needs a second, independent artefact: the audit read-back
**is** that artefact for the row, and the owner's sign-off is what promotes MP-46 from VERIFIED to ACCEPTED.

## 8. Status in this window, stated plainly

| Item | State |
|---|---|
| Denial contract pinned by DB-free tests (count, fields, no duplicate, no secrets, forged identity) | **TESTED** — `18 passed` (`var/w45_denial_contract.txt`; 2.83 s on the first run, 1.30 s on the re-run — the count is the claim, not the clock); two mutations each caught by the test that guards the weakened invariant |
| Persistence half (`tests/test_denial_audit.py`, `tests/test_display_admin.py`) | **BLOCKED (B-5)** — no PostgreSQL on this host |
| The controlled procedure above | **PREPARED**, reviewed against the source |
| Live denial evidence on a deployed host | **PENDING** — needs D-10 authorisation and the demo host; nothing was executed |
| MP-46 overall | **IMPLEMENTED + TESTED (contract)**, **NOT VERIFIED** |

No claim in this document was made from memory: the module names, constant names, routes and query parameters
were read from `backend/common/denial_audit.py`, `backend/queuing/displays.py` and `backend/audit/main.py` in this
window.

