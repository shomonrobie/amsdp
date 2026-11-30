# AMSDP - Include Doctor's Name in Queue Announcements - Implementation Report v1.0

- **Date:** 2026-11-30
- **Feature:** *Include Doctor's Name in Queue Announcements* (owner-approved 2026-11-30)
- **Supersedes:** **OD-3** and **ANN-007** (which deliberately kept the doctor's name out of the
  spoken announcement). Superseded, not erased: both are recorded here and remain readable in
  their original documents.
- **Domain(s):** queue announcements, backend configuration/resolver + API, frontend admin UI,
  multi-tenant/branch precedence, audit
- **Status, stated per artefact:**
  - **IMPLEMENTED** - yes, end to end in the working tree (resolver, policy, API, payload fields,
    audible gating, administration screen, bilingual copy).
  - **TESTED** - yes for the pure rules and the whole frontend suite (real run, counts in §8);
    **no** for the DB-backed backend modules in this window (§8.3), which could not be executed
    here.
  - **VERIFIED** - **no.** No browser run, no live API call and no database read on this host.
    Nothing in this report is `ACCEPTED`.
- **Report location:** `docs/implementation/` (`.clinerules` §11). No document was moved, renamed,
  overwritten or deleted, so no migration-manifest entry is owed.

---

## 1. What the owner decided, and what changed

Until 2026-11-30 the product rule was that a queue announcement must **never** speak the doctor's
name (OD-3) and the announcement text therefore contained no name (ANN-007). The owner changed the
rule. The new requirement is not "always speak the name": it is that **each facility and each
branch decides**, that a platform administrator keeps an organization-level policy, and that the
value which is actually in force is visible to an administrator. That is a fan-out over three
authorities, so the change is not a wording edit in `content.js` alone:

| Layer | What had to change |
|---|---|
| Configuration | A resolved policy with three inputs instead of a constant |
| Queue payload | Two additive fields on every entry, so no client has to guess |
| Audible path | Both announcement paths read the flag; only a literal `true` speaks a name |
| Administration | A screen with all three slots, their precedence and the resolved value |
| Copy | Every caption and every refusal in Bangla and English |

**The safe default survives the reversal.** An installation that upgrades into this feature keeps
announcing without a doctor's name until an administrator turns it on
(`DOCTOR_NAME_ANNOUNCEMENT_DEFAULT = False`), so the change cannot make a facility audible in a way
nobody chose. That is the one property of OD-3/ANN-007 worth keeping, and it is kept.

## 2. Precedence - the three authorities and their slots

Resolution is **most specific wins**, and each authority has its own stored slot, so one
authority's write never erases another's:

| Rank | Authority | Stored in | States | Who may write |
|---|---|---|---|---|
| 1 (wins) | **Branch override** | `branches.config["doctor_name_announcement_config"]` | `true`, `false`, `"inherit"` | `org.manage` (Organization Admin) |
| 2 | **Organization Admin** (organization-wide) | `organizations.config["doctor_name_announcement_config"]` | `true`, `false`, *absent* (= follow) | `org.manage` |
| 3 | **AMSDP Admin** (platform, per organization) | `organizations.config["doctor_name_announcement_config"]["platform"]` | `true`, `false`, *absent* (= withdraw) | `platform.admin` only |
| 4 | **Default** | nowhere - the code constant | `false` | nobody |

Three distinctions are load-bearing and are preserved everywhere (server, payload, screen, tests):

- **`inherit` is not `disabled`.** A branch with `"inherit"` follows its organization; a branch
  with `false` refuses the name even when the organization says yes. Storing the first as the
  second would silently defeat a branch's own decision.
- **"Follow" is the absence of a decision, not a `false`.** Withdrawing the organization-wide value
  is a `DELETE`, and withdrawing the platform policy is the string `"inherit"` - never `false`,
  which would mean "decided: stay silent".
- **Provenance travels with the value.** `doctor_name_policy_source` is `"branch"`,
  `"organization"`, `"platform"` or `"default"`, so an operator can tell an override from an
  inherited value without opening the screen.


## 3. The API the screen mirrors (read from the source, not assumed)

`backend/organization/doctor_name_announcement.py` mounts three routers; the screen calls exactly
these routes and nothing else:

| Method | Route | Authority | Notes |
|---|---|---|---|
| `GET` | `/api/v1/orgs/{org_id}/doctor-name-announcement-config` | authenticated staff in scope | The organization view: effective value, `source`, both slots with provenance, every branch resolved with its own value/source, plus `branch_summary` |
| `PUT` | same | `require_permission("org.manage")` | Body `{"include_doctor_name": true\|false}` - strictly a boolean (`422` otherwise); audited with before/after |
| `DELETE` | `.../doctor-name-announcement-config/organization` | `require_permission("org.manage")` | **Withdrawal**: the organization follows the platform policy again. Its own sub-path - the withdrawal is not a write of `false` |
| `GET` | `.../branches/{branch_id}/doctor-name-announcement-config` | authenticated staff in scope | One branch's value, its source and what it inherits |
| `PUT` | same | `require_permission("org.manage")` | Body `{"include_doctor_name": true\|false\|"inherit"}`; audited before/after |
| `GET` | `/api/v1/platform/doctor-name-announcement-config` | `require_permission("platform.admin")` | Every organization's platform slot, the resolved value, and `organization_overrides_platform` |
| `PUT` | same | `require_permission("platform.admin")` | Body `{"include_doctor_name": true\|false\|"inherit", "organization_ids": [...]}`; `"inherit"` withdraws; audited with `record_platform_audit`, action `doctor_name_announcement_config.platform_updated` |

Scope is derived from the token, never the body (`_scoped_org`), and a foreign organization is
answered non-disclosingly - cross-tenant access fails closed, per `.clinerules` §3. The platform
endpoint is the **only** surface with `platform.admin`; an Organization Admin cannot reach it by
calling the URL directly, which is why the screen's platform slot is gated rather than merely
hidden.

## 4. Server resolution and the payload

| File | Role |
|---|---|
| `backend/common/config.py` (`get_doctor_name_announcement_config`, `DOCTOR_NAME_ANNOUNCEMENT_CONFIG_KEY`) | **The one resolver.** Reads both config JSONs, applies the four-rank precedence, returns the effective value plus each slot and its `source`. The API view, the queue payload and the audit trail all read this function, so they cannot disagree |
| `backend/queuing/announcement_policy.py` | The queuing service's single read point: `policies_for_entries()` batches the lookup per page (`{(org_id, branch_id): policy}`, two queries regardless of page size - the pattern `_rooms_for` already uses), `policy_for_entry()` for single-entry actions, `announcement_fields()` for the payload |
| `backend/queuing/main.py`, `backend/queuing/recovery.py` | Publish the two additive fields on every queue entry and on the call response |

The payload contract, in one line: **`include_doctor_name` is always present and `false` unless
something explicitly turned it on**, and `doctor_name_policy_source` says why. Additive only - no
existing key changed shape, so an older client keeps working and simply ignores them.

## 5. The audible path - where the flag is actually obeyed

| File | Behaviour |
|---|---|
| `frontend/pages/queue.js` | Copies `entry.include_doctor_name` into `includeDoctorName` for the announcer. It does **not** read the organization policy itself |
| `frontend/lib/announcements/call-announcer.js` | `includeDoctorName: entry.include_doctor_name === true` - a strict comparison against the server's answer |
| `frontend/lib/announcements/content.js` | `const requested = source.includeDoctorName === true;` - only a literal `true` selects the named sentence; an absent, `null`, `"true"` or `1` value speaks the nameless one |
| `frontend/lib/announcements/segments.js` | `const nameRequested = source.includeDoctorName === true;` - the segment list includes the doctor's name segment only then, and the same flag decides which approved clip set is used |

The strictness is deliberate and is tested: a corrupt or hostile payload can never make a facility
audible. The **12 approved Bengali recordings from the 2026-11-30 audio revision were not modified**
in this window, and no announcement wording was re-approved here - this report records the policy
plumbing and the screen, not a change to the approved voice assets.

## 6. The administration screen

Two new frontend artefacts; the page itself gained an import and one mounted element.

| File | Role |
|---|---|
| `frontend/lib/queue/doctor-name-announcement.js` (new, 16,267 B / 416 lines) | Every decision, with no JSX: path builders, payload readers, the draft/diff/save plan, the label keys and the capability helpers |
| `frontend/components/queue/DoctorNameAnnouncement.js` (new, 11,225 B / 247 lines) | The card: state, the three slots, the captions, save/reset. It renders what the module decided and hand-builds no request |
| `frontend/pages/queue-settings.js` | Mounts `<DoctorNameAnnouncement orgId={orgId} />` inside the shell, beside the walk-in card. The page keeps its single top-level `return` |
| `frontend/lib/i18n.js` | ~35 `dna*` keys, each present in **both** Bangla and English |

What the module guarantees, and why each guarantee exists:

- **Reading is as strict as the server.** `readOrgView` treats a value as enabled only when it is
  `=== true`; anything else reads as disabled. So the screen cannot display an audible state the
  resolver would not produce.
- **`inherit` / `follow` / `withdraw` never collapse into `false`.** `pendingChanges` compares
  against the stored state, and `savePlan` turns `follow` into `DELETE` and `withdraw` into
  `"inherit"`.
- **One ordered plan, weakest authority first.** Requests are emitted platform -> organization ->
  branch, so a general write can never land after the specific one that supersedes it; only changed
  scopes travel, and a no-op produces no request at all (`dnaNoChanges`) rather than an audit row
  for doing nothing.
- **A platform write is organization-scoped from this screen.** The body carries
  `organization_ids: [orgId]`: a facility's settings screen may set *this* facility's platform
  policy, never a platform-wide one.
- **An unauthorized platform change is refused, not dropped.** Without `platform.admin`,
  `savePlan` returns `{ok: false, error: 'dnaPlatformOnly'}` and the card shows the refusal.
- **A mid-plan refusal re-reads before it reports.** If the third request 403s, the first two may
  have applied; the card re-reads the organization view and shows the server's own message, so what
  the operator sees matches what is stored.
- **Read-only is stated, not implied.** Without `org.manage` the controls are disabled and the card
  says why (`dna-read-only`). The server still refuses the write - a disabled control is not
  authorization.
- **The effective value and its authority are always on screen**, per organization and per branch,
  so an override is never mistaken for an inherited value.

## 7. Files touched

New:

- `frontend/lib/queue/doctor-name-announcement.js`
- `frontend/components/queue/DoctorNameAnnouncement.js`
- `frontend/tests/doctor-name-announcement-settings.test.mjs`
- `backend/organization/doctor_name_announcement.py`, `backend/queuing/announcement_policy.py`
  (present in the working tree; see §8.3 for what was executed against them)

Modified:

- `frontend/pages/queue-settings.js`, `frontend/lib/i18n.js`,
  `frontend/tests/queue-settings.test.mjs`
- `backend/common/config.py`, `backend/queuing/main.py`, `backend/queuing/recovery.py`,
  `backend/organization/main.py`
- `frontend/pages/queue.js`, `frontend/lib/announcements/{content,segments,call-announcer}.js`

No schema change and no migration: the policy lives in the existing `organizations.config` and
`branches.config` JSON columns, so there is nothing for Alembic to do and nothing that can drift.
No commit, no push, no deployment. The Ubuntu `amsdp` database was not touched.


## 8. Evidence - what was actually executed in this window

### 8.1 Frontend, whole suite (executed)

```
cd frontend
node --test tests/*.test.mjs      ->  exit 0
tests 710 | pass 708 | fail 0 | skipped 2
```

The two skips are the pre-existing skips (no browser-only checks). Zero failures; the arithmetic
was not adjusted to make a number look better.

### 8.2 Frontend, this feature only (executed)

```
node --test tests/doctor-name-announcement-settings.test.mjs tests/queue-settings.test.mjs
tests 29 | pass 29 | fail 0
```

`tests/doctor-name-announcement-settings.test.mjs` proves, without a browser: strict reading of the
server view; the three branch states; separate organization and platform slots; no-op save carries
nothing; only changed scopes travel; `follow` is `DELETE`; the plan's ordering; the platform refusal;
`withdraw` -> `"inherit"` for this organization only; path building and encoding; the capability
map; Bangla/English parity for every caption and refusal; and the page/component shape (including
that no `include_doctor_name` payload is hand-built in the component).

### 8.3 Backend, this feature

```
python -m pytest backend/tests/test_doctor_name_announcement_policy.py          -> 25 passed
python -m pytest backend/organization/tests/test_doctor_name_announcement_api.py -> 32 errors
python -m pytest backend/queuing/tests/test_queue_doctor_name_announcement.py   -> 43 errors
```

The 25 policy tests (the pure precedence rules) pass. Every error in the other two modules is the
same **setup** error:

```
psycopg2.OperationalError: connection to server at "127.0.0.1", port 5433 failed:
Connection refused (0x0000274D/10061)
```

This host has no PostgreSQL and no Docker, so the DB-backed modules cannot open a session and fail
in fixture setup - before a single assertion runs. **This is environmental, not a regression:** an
unrelated database module in the same tree (`backend/tests/test_queue_history.py`) fails identically
in 3.48 s. Those two modules are therefore **written but NOT executed here**, and are reported as
such rather than as passing.

### 8.4 Production build (executed)

```
cd frontend
npm run build                     ->  exit 0
/queue-settings        5.11 kB         120 kB      (compiled, dynamic)
```

This is the only compiler-level verification available without a browser, and it covers the new
component's JSX - the check that the source-contract tests cannot make.

### 8.5 Not executed at all

No browser run, no live API call, no database read or write, no audio playback, no second terminal,
no migration (none is needed). `VERIFIED` is therefore **not** claimed for anything here.


## 9. Defects found while verifying, and how each is now guarded

Verification earned its keep again - three real defects were found and fixed, none of them visible
in a green "it compiles" signal:

| # | Defect | Consequence if shipped | Fix and guard |
|---|---|---|---|
| **D-1** | The withdrawal request used the config path itself (`DELETE .../doctor-name-announcement-config`) instead of the backend's `/organization` sub-path | Every "follow the platform policy" action would have **404'd**, with nothing in the UI to explain why | New `organizationWithdrawPath()` builds the suffix once; the test asserts the exact URL **and** that the backend really mounts `@router.delete("/organization")`, so the two cannot drift apart silently |
| **D-2** | The card component was appended to `pages/queue-settings.js` after the file's closing tags, leaving the page's own tail stranded mid-file | The page would not have compiled; the walk-in card would have been lost with it | The component moved to `frontend/components/queue/DoctorNameAnnouncement.js` (where `QueueAnnouncements.js` already lives); the page imports and mounts it inside the shell and keeps its single top-level `return`. `npm run build` exit 0 is the proof it now compiles |
| **D-3** | Source-contract assertions pointed at the page for markup that had moved to the component | Tests would have passed against the wrong file - or failed for the wrong reason after the move | Both test files read `CARD` (the component) for card shape and `PAGE` (the page) for mounting; the page-side assertion is now positive (`<DoctorNameAnnouncement orgId={orgId} />`), not a proxy |

## 10. What is NOT verified, and the open items

- **No browser run.** The card has never been rendered in a real browser in this window; the build
  proves it compiles, not that it looks or behaves correctly on screen (layout, focus order,
  Bangla text wrapping).
- **No live API call.** The seven routes are read from source and mirrored by tests; no request was
  made. A refusal (`403`) and a cross-tenant `404` are therefore unobserved here.
- **No database read.** The stored shape (`organizations.config["doctor_name_announcement_config"]`,
  the `platform` sub-key) is asserted by the pure tests against the documented JSON, not by reading
  rows.
- **DB-backed backend modules unexecuted** (§8.3) - needs a host with PostgreSQL on 5433.
- **No audio playback and no listening test.** The 12 approved Bengali samples are unchanged, but
  whether a named announcement sounds right is a human listening step that has not happened.
- **`O-1` - the branch write needs a branch row.** A facility with no branches has nothing to
  override and only the organization slot applies; that is correct by construction, but it is worth
  the owner knowing that a single-branch facility still shows both slots.
- **`O-2` - the platform write is deliberately organization-scoped from this screen.** A
  platform-wide policy for *all* organizations is possible through the API
  (`organization_ids` omitted) but has no UI. Building one is a separate decision.

## 11. Governance and skill compliance

Per `.clinerules` §6, stated explicitly rather than implied:

- **Applicable governance documents** (§4 routing rows *Frontend UI*, *Backend API*, *Multi-tenant
  data*, *Audit*, *Queue/workflow*, *Documentation*): `docs/governance/AMSDP_Docs_Index_V1.0.md`
  (read first, as §12 requires), `docs/product/AMSDP_Business_Rules_V1.0.md` (tenant isolation and
  audit rules), `docs/governance/AMSDP_Engineering_Governance_Assessment.md` §3 (the adapted
  `saas-frontend-ux.md`, `saas-application-security.md`, `saas-multitenant-data.md` and
  `saas-observability.md` instructions), and the QUE-006 announcement reports the feature changes.
- **Evidence that their instructions were followed:** the tenant is derived from the token
  (`_scoped_org`), the platform surface is the only `platform.admin` path, every write is audited,
  denials are recorded by the service-wide denial audit, the UI is not treated as the safety
  boundary, the migration count is zero because no schema changed, and this report states its
  location per §11.
- **Skills:** **none installed** in this workspace (§5 registry verified empty), so the governance
  documents above were used instead - no skill usage is claimed.
- **Tests and verification performed:** the real counts in §8. Nothing was suppressed, skipped or
  loosened to reach green; the three defects in §9 were fixed, not worked around.
- **Deviations and exceptions:** the DB-backed backend modules could not run (§8.3), reported as an
  environmental limitation and not as a pass. No `VERIFIED` claim is made.
- **Documents created:** this report. Appended, in the same task: `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md`
  (§36), `docs/governance/AMSDP_Docs_Index_V1.0.md` (Revision 86 registration), and
  `docs/audit/AMSDP_Phase_3_Queue_DQDS_QUE-006_Gap_Analysis_V1.0.md` (Appendix D Amendment A-2,
  recording the supersession of OD-3/ANN-007). Nothing was moved, renamed or deleted.

## 12. Exact commands run in this window

```powershell
cd frontend; node --test tests/doctor-name-announcement-settings.test.mjs tests/queue-settings.test.mjs
cd frontend; node --test tests/*.test.mjs
cd frontend; npm run build
python -m pytest backend/tests/test_doctor_name_announcement_policy.py -q
python -m pytest backend/organization/tests/test_doctor_name_announcement_api.py -q
python -m pytest backend/queuing/tests/test_queue_doctor_name_announcement.py -q
python -m pytest backend/tests/test_queue_history.py -q -x    # environmental control (same refusal)
```

Nothing was staged, committed, pushed, deployed or installed. The Ubuntu `amsdp` database was not
touched, no schema changed, and no approved voice asset was modified.

