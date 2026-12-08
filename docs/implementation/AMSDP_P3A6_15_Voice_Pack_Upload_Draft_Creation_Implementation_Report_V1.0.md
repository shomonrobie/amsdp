# AMSDP — O-P3A6-15 Implementation Report: an organisation can create a voice pack from the screen

> **Task ID:** `AMSDP-O-P3A6-15-2026-12-08`
> **Finding:** **O-P3A6-15** = **D-3** / **P1-3** — *"There is no operator path to create or upload a voice pack"*,
> recorded as **D-3** in `docs/implementation/AMSDP_P3A6_12_Published_Organisation_Voice_Pack_Readiness_Assessment_V1.0.md`
> §5 (line 205) and scheduled as **P1-3** in its §10 (line 412); carried forward by name as
> `O-P3A6-15` (no upload UI) in `docs/deployment/AMSDP_O_P3A6_13_Voice_Pack_Storage_Assessment_and_Infrastructure_Approval_Request_V1.0.md` §15.3 (line 824).
> **Date:** 2026-12-08 · **Branch:** `hackathon-mvp` · **Workstation HEAD at package start:** `7c386d032fbcff75da91df7d84dce55188024831`
> **Grade (`.clinerules` §7):** **IMPLEMENTED · TESTED** — **NOT VERIFIED live · NOT ACCEPTED**
> **Written to:** `docs/implementation/` (`.clinerules` §11). No document was moved, renamed or deleted, so
> **no migration-manifest entry is due** (§11). Docs Index: **Revision 158**.

---

## 1. The gap, stated exactly

`/voice-packs` let an organisation list packs, audition clips, run lifecycle actions, read version history,
edit configuration and roll back — and let it **create nothing**. The route that creates a pack version had
existed since W3 and had **no caller anywhere in `frontend/`**:

```
$ git grep -n "api/v1/voice-packs" -- frontend/     (before this package)
frontend/lib/voice-pack-admin.js:63   …  GET   /versions
frontend/lib/voice-pack-admin.js:…    …  POST  /{id}/{action}
frontend/lib/…                        …  PUT   config, POST rollback
                                       → no POST to the collection itself
```

The consequence recorded in D-3 was precise and is worth repeating without softening it: **creating an
organisation pack required `curl` with base64 audio.** A product cannot claim a facility "publishes its own
voice" when the only way to put a voice into the system is a shell command, and §11 of the P3A6-12 assessment
— the procedure for producing a real published organisation pack — was therefore not repeatable by an operator.

P1-3's own acceptance evidence was two-part: *"A UI test that creates a draft pack and sees it listed; a
manual browser run."* **This package delivers the first and only the first** — see §8.

## 2. The server contract, read rather than assumed

Nothing here was inferred from the client. Every claim below was read out of the backend in this session and is
pinned by a test that re-reads the same files (§6, tests 1–2, 9–10).

| Fact | Where | What it constrains in this package |
|---|---|---|
| Route and capability | `backend/organization/voice_packs.py:55` `APIRouter(prefix="/api/v1/voice-packs")`; `:512` `@router.post("", status_code=201)`; `:514` `Depends(require_permission("org.manage"))` | The client posts to the collection, expects **201**, and gates the tab on `org.manage` |
| Tenant scope | `:529` `_scope_of(auth, data.organization_id)` — resolved from the token | The body carries the caller's own `organization_id`; it is never chosen in the UI |
| Refusal shape | `:533-537` `HTTPException(422, {"message": …, "problems": result["problems"]})` | A 422 is a **list**, rendered verbatim; `apiFetch` surfaces it as `err.body` |
| Order of work | `:515-527` docstring — validate *everything* before a byte is written | The form must not depend on partial success |
| Version inference | `:544-552` family keyed on `(organization_id, language, voice_name)`, `policy.next_version` | The suggested id/version mirrors that key, so a second upload does not collide |
| Resulting status | `:562` `status=policy.PACK_STATUS["DRAFT"]`; `:566` `available_to_organizations=False`; `:567-569` `validation_status`, `review_status="pending"` | **An upload is a draft.** No lifecycle control belongs behind the upload tab |
| Ceilings | `voice_pack_policy.py:612-619` `MAX_ASSET_BYTES = 8 MiB`, `MAX_PACK_BYTES = 64 MiB`, `MAX_PACK_ASSETS = 250`, `MAX_SAMPLE_RATE`, `MAX_ASSET_SECONDS`; `:623` `SUPPORTED_CONTAINERS = ("wav","mp3","m4a")` | Client-side pre-checks name the same numbers so an operator learns the ceiling before a 64 MiB upload |
| Role/capability policy | `voice_pack_policy.py:60` `VOICE_CONFIG_ROLES = ("super_admin","org_admin")`; `:192` membership test; `:63` `PLATFORM_ROLES` | `mayUpload` mirrors the tuple the server tests, not a guess |
| The ids the terminal resolves | `frontend/lib/announcements/segments.js:61-74` `ROLES[language]` — four phrase ids per language plus ten digit ids | The asset ids this form mints are those exact strings, so the manifest needs no `roles` override |

**The design conclusion follows from the last two rows together.** Because the server already refuses a pack
whose required phrases are absent (`missing_required_asset`, `role_not_recognised`), and because the *terminal*
is the thing that will actually fail if a needed clip is missing, the form does not merely upload files — it
tells the operator, before the POST, which role and which digit is still silent.


## 3. What was implemented

Three files of product code, one test module, one dictionary addition. **No backend change, no schema, no
migration, no permission widened, no compose change, no configuration touched.**

### 3.1 `frontend/lib/voice-pack-upload.js` (new, 623 lines) — the decisions, pure

Everything the screen may decide is decided here, without a DOM, without `fetch` and without React, so the
suite can import it under `node --test` in a project that has no DOM harness:

`UPLOAD_CAPABILITY` (`org.manage`), `UPLOAD_PATH` (`/api/v1/voice-packs`), `PACK_ID_RE`, `SAFE_SEGMENT_RE`,
`MAX_ASSET_BYTES` / `MAX_PACK_BYTES` / `MAX_PACK_ASSETS`, `EXTENSION_CONTAINER`, `REQUIRED_TEXT_FIELDS`,
`ROLE_STEMS` (per language), `ROLE_KEYS`, `ROLE_LABELS`, `DIGIT_IDS`, `digitAssetId`, `phraseAssetId`,
`stemOf`, `acceptedStems`, `assetForPath`, `requiredIds`, `roleMap`, `missingRoleKeys`, `missingDigits`,
`isSafePath`, `pathOfFile`, `buildManifest`, `packProblems`, `uploadPayload`, `slugOf`, `familyOf`,
`nextVersionOf`, `suggestPackId`, `mayUpload`, `sha256Hex`, `PROBLEM_LABELS`, `problemReason`,
`problemSubject`, `problemLabel`, `bytesToBase64`, `base64ToBytes`, `describeFile`, `readFileAsBase64`,
`describeFiles`.

The browser-only readers (`describeFile*`) are isolated at the foot of the module behind a comment, so the pure
checks above import cleanly where `File`, `atob` and `btoa` need not exist.

### 3.2 `frontend/components/voice-packs/PackUploadForm.js` (new, 321 lines) — the screen, thin

Metadata (language, voice name, pack id, description, personality), a **suggest id/version** action, a
multi-file picker that hashes each clip once, a per-file row carrying path / size / SHA-256 / role / problem, a
**role-and-digit completeness panel** that names what is still missing, the pack-level problem list, and one
`POST`. On 201 it reports the created id, clears itself and calls `onCreated()` so the library reloads; on 422 it
renders the server's `problems` array verbatim.

### 3.3 `frontend/pages/voice-packs.js` (+33 / −14) — one gate, one tab

`mayCreate = mayUpload(user) && can(UPLOAD_CAPABILITY, user)`; a `vp-tab-upload` button rendered only when
`mayCreate`; the panel rendered only for `tab === 'upload' && mayCreate`; `onCreated={loadPacks}`. The
existing two-way `tab === 'library' ? … : <ConfigPanel>` ternary became two independent conditions so the upload
tab did not fall through to the configuration panel — a defect this package would otherwise have introduced.

### 3.4 Design decisions, and why each is the one taken

| # | Decision | Why |
|---|---|---|
| **A** | The **browser computes SHA-256 itself** (`sha256Hex`, hand-rolled, no dependency) over the same bytes it base64-encodes | The server verifies both the per-file and the manifest checksum, and sniffs the real container; a digest taken from a second read of the file, or from a different buffer, could describe a different clip from the one sent. Hashing and encoding happen in one pass over one `Uint8Array` |
| **B** | **One vocabulary, two shapes.** Client-predicted codes are `ui:<reason>:<subject>`; the server's are `<subject>:<reason>` | The translation table is then shared, and an unrecognised server code is still *shown*, never swallowed |
| **C** | The form **refuses to send what `packProblems` rejects, and re-checks at submit** | A stale render (a file removed while the button was enabled) must not be able to send a body the operator never saw |
| **D** | The **id/version suggestion follows `(language, voice_name)`** — the same family the server's uniqueness rule keys on | Suggesting `vp-<lang>-<voice>-v<n+1>` from the wrong family would produce the 409 the server raises at `:549-552` |
| **E** | The capability is **`org.manage`**, the route's own dependency, **and** the role list is `VOICE_CONFIG_ROLES` | Two gates that both already exist; the UI one is a courtesy, the server one is the authority (§3 non-negotiable) |
| **F** | The upload tab creates **a draft only** | The route stores `DRAFT`, `available_to_organizations=False` and `review_status="pending"`. Approve/publish stay `super_admin` — D-5 is an open PO decision and is not pre-empted here |
| **G** | **Files are named, not numbered** — `token-number.wav`, `digit-7.mp3`, `no-room.m4a` … map to roles via `ROLE_STEMS` | The mapping uses the catalogue's own role names, so the manifest's asset ids are exactly `segments.js` `ROLES[language]` and no `roles` override is needed |

## 4. Files

| File | Change | Size |
|---|---|---|
| `frontend/lib/voice-pack-upload.js` | **new** — the pure upload library (§3.1) | 26,366 B / 623 lines |
| `frontend/components/voice-packs/PackUploadForm.js` | **new** — the create form (§3.2) | 13,651 B / 321 lines |
| `frontend/pages/voice-packs.js` | **edited** — capability gate, third tab, `onCreated` | 26,916 B / 656 lines, **+33 / −14** |
| `frontend/lib/i18n.js` | **edited** — 40 screen keys and 35 problem-code sentences, **in both languages** | 170,514 B / 1,811 lines, **+155 / −0** |
| `frontend/tests/voice-pack-upload.test.mjs` | **new** — 17 tests (§6) | 24,177 B / 478 lines |
| `docs/implementation/AMSDP_P3A6_15_Voice_Pack_Upload_Draft_Creation_Implementation_Report_V1.0.md` | **new** — this report | — |
| `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` | **§112** — execution record | — |
| `docs/governance/AMSDP_Docs_Index_V1.0.md` | **Revision 158** + the `implementation/` row | — |

## 5. The refusal vocabulary — one table, two shapes

`packProblems` predicts 17 codes from what the screen can see; the form also accepts the server's **422 list**
verbatim. Both arrive as one string per problem, and the module reads the subject and the reason out of either
shape:

| Shape | Example | Produced by |
|---|---|---|
| `ui:<reason>:<subject>` | `ui:empty_payload:digit-5.mp3` | `packProblems` (client, pre-flight) |
| `<subject>:<reason>` | `file no-room.wav:unsupported_extension` · `asset en.digit.3:missing_file` · `pack:too_large` | `voice_pack_policy` / `voice_packs.py` (server, 422 / 409 / validate) |

**A defect found while testing, and fixed rather than worked around.** The first version of `problemSubject`
stripped the reason by slicing on the *last* colon in both shapes. For `ui:<reason>:<subject>` the reason is the
**middle** field, so the function returned `""` for every client problem and the screen would have filed a
file-level fault under the pack-level list — a silent mis-report, not a crash. The rewritten function branches
explicitly on the `ui:` prefix (`voice-pack-upload.js:513-530`) and test 13 pins both shapes.

Client-predicted codes (`PROBLEM_LABELS`, 17 + a catch-all): `invalid_id`, `invalid_language`,
`missing_voice_name`, `missing_description`, `missing_personality`, `no_assets`, `too_many_assets`,
`unsupported_extension`, `empty_payload`, `asset_too_large`, `too_large`, `path_traversal`, `invalid_path`,
`duplicate_file`, `missing_required_asset`, `role_not_recognised`, `duplicate_role` — plus `vpuProblemOther`.

Server-only codes translated but **not predicted** (17), because the client cannot sniff a container, re-hash the
whole pack or judge sample rates: `invalid_payload`, `unrecognised_container`, `extension_mismatch`,
`checksum_mismatch`, `manifest_checksum_mismatch`, `orphan_asset`, `asset_not_object`, `not_a_list`,
`not_an_object`, `language_mismatch`, `invalid_checksum`, `unsupported_container`, `sample_rate_out_of_range`,
`channel_count_unsupported`, `duration_out_of_range`, `duplicate_asset_id`, `duplicate_asset_path`.

**An unknown code is never hidden.** `problemLabel` falls back to `vpuProblemOther` *and the raw code is still
rendered beside the sentence*, so a server code added after this package is visible to the operator rather than
silently swallowed — the report of a refusal is part of the refusal.

## 6. The 17 tests, and what each one actually proves

`frontend/tests/voice-pack-upload.test.mjs`. Several of the seventeen read the **backend source** and the
**shipped catalogue** rather than a copy of them, so a future change to the policy turns this suite red instead
of silently diverging — which is the failure mode this repository has met before (D-6: a 250-asset server
ceiling against a 60-clip client one, with nothing binding the two).

| # | Test | What it holds |
|---|---|---|
| 1 | every mirrored constant is the policy constant, read from the policy file | `MAX_ASSET_BYTES`, `MAX_PACK_BYTES`, `MAX_PACK_ASSETS`, `SUPPORTED_CONTAINERS`↔`EXTENSION_CONTAINER` and `VOICE_CONFIG_ROLES` are parsed out of `voice_pack_policy.py` **at test time** and compared |
| 2 | the route and the capability are the ones the router declares | `UPLOAD_PATH` / `UPLOAD_CAPABILITY` match `voice_packs.py:55` and `:512-514`; and the create route is a **draft registration** — it contains no `_transition(` and no `AUDIT_ACTION[`, and does contain `policy.PACK_STATUS["DRAFT"]` and `available_to_organizations=False` |
| 3 | `sha256Hex` is SHA-256 — compared against `node:crypto` over awkward lengths | the hand-rolled digest equals `createHash('sha256')` at 0, 1, 55, 56, 63, 64, 65, 119, 120 bytes and 1 MiB, i.e. across both padding boundaries and the 512-bit block edge |
| 4 | base64 round-trips the bytes it is given | `bytesToBase64` → `base64ToBytes` is the identity, including across the chunk boundary a multi-megabyte clip crosses |
| 5 | the asset ids this form mints are the ids the terminal resolves | `ROLE_STEMS` → ids equal `segments.js` `ROLES[language]`; `DIGIT_IDS` equal the ids `digitIds()` builds |
| 6 | a file name maps to one role, a digit, or nothing | `token-number` / `no-room` / `proceed-to-room` / `room-suffix` (en) and `room-prefix` / `room-locative` (bn); an unknown stem maps to **nothing** rather than to a guess |
| 7 | `roleMap` and the coverage helpers agree with each other | `missingRoleKeys` and `missingDigits` are derived from the same map, so the panel cannot say "complete" while a slot is empty |
| 8 | the manifest describes the audio being uploaded, and nothing it invents | every asset row carries `id`, `playbackFile`, `required` and `checksum`; no row appears for a file that was not supplied |
| 9 | a complete draft raises nothing; every fault raises its own code | the clean case is `[]`; then one fault at a time, each asserted **by the name of the file it is on** — `ui:empty_payload:digit-5.mp3`, `ui:unsupported_extension:no-room.ogg`, `ui:asset_too_large:proceed-to-room.wav`, `ui:duplicate_file:no-room.wav`, plus pack-level `ui:*` codes |
| 10 | the request body sends one organisation id — the caller's own — and no version | `uploadPayload` takes `organization_id` from the token object, never from a draft field; no `version` is sent, so the server's `next_version` decides |
| 11 | the suggested id and version follow the family already stored | `nextVersionOf` / `suggestPackId` key on `(language, voice_name)` and ignore other voices' versions |
| 12 | the form opens only for a role the policy names as a pack manager | `mayUpload` is true for `org_admin` and `super_admin`, false for `doctor`, `receptionist`, `branch_admin`, a missing user and an empty object — the tuple read from the policy in test 1 |
| 13 | a problem code keeps its subject and finds its translation | both shapes: `ui:path_traversal:../x.wav` → subject `../x.wav`; `file a.wav:unsupported_extension` → subject `a.wav`; `pack:too_large` → `''`; every label resolves to a `vpu*` key |
| 14 | every code the upload validator appends has a wording, in both languages | every code string appearing in `voice_pack_policy.py` maps to a key that exists in **both** dictionaries |
| 15 | every label the form uses is translated in both languages | every `vpu*` literal the form references exists in `bn` **and** `en` |
| 16 | the screen creates a draft and offers nothing it cannot do | the page renders `vp-tab-upload` only under `mayCreate`, the panel only for `tab === 'upload' && mayCreate`; page and form both call `can(UPLOAD_CAPABILITY, user)` with the same two arguments; no approve/publish/retire control appears in the upload panel |
| 17 | `describeFile` reads, hashes and base64s the same bytes once | a real `File` (Node 24) yields `path`, `bytes`, `byteLength`, `base64`, and a digest matching `node:crypto` over the decoded bytes |

## 7. Executed evidence — real output, copied from the run

| Command | Result |
|---|---|
| `node --test tests/voice-pack-upload.test.mjs` | **tests 17 · pass 17 · fail 0 · skipped 0 · duration_ms 113.7** |
| `npm test` (whole frontend suite) | **tests 1007 · pass 1005 · fail 0 · skipped 2** — baseline before this package was 990 / 988 / 2, so **+17 tests and no regression** |
| `npm run build` | **exit 0** — `/voice-packs` compiled to **12.6 kB / 158 kB** first load; no warning or error line attributable to the new files |
| Negative control | `UPLOAD_CAPABILITY` changed `org.manage` → `org.read` → **tests 17 · pass 16 · fail 1**, the assertion reading `actual: 'org.read', expected: 'org.manage'`. File restored, then confirmed byte-for-byte (`sha256 B83827EA…719B` identical before and after) and the suite re-run at **17 / 17** |
| Node / platform | **v24.12.0**, Windows workstation `E:\amsdp` |
| Database, deployment, configuration | **none** — no migration, seed, config change, container restart or deployment was performed |

The **two skips** are the pre-existing `next/dist/build/swc` JSX assertions (this install ships no swc). They are
not new, and they are not counted as passes.

## 8. What is not proven, stated rather than glossed

Every item below is a real gap between "the code is right" and "an operator has uploaded a pack".

1. **No POST has ever left this screen.** Doing so would create a `voice_packs` row and a pack directory — a
   **live business-record write**, which `.clinerules` §15.3 reserves for its own approval and which §13.5
   forbids doing casually against `amsdp`. So the 201 path is proven by reading the route and by asserting the
   body shape, **not** by executing it. P1-3's second acceptance item — *"a manual browser run"* — is
   **outstanding**.
2. **No browser has rendered the form.** This project has no DOM harness; the frontend suite is `node --test`
   over pure modules plus source assertions. That the component *parses and builds* is proven (`npm run build`
   exit 0). That it *renders, hashes, uploads and lists* is not.
3. **The 422 rendering is asserted from source, not observed.** The form reads `err.body.problems`, which is
   exactly what `apiFetch` attaches (`lib/auth.js:107-110`) and exactly what the route raises
   (`voice_packs.py:536-537`) — but no real 422 was seen arriving.
4. **Audio validity is not pre-checked in the browser.** `sample_rate_out_of_range`, `channel_count_unsupported`,
   `duration_out_of_range` and `unrecognised_container` are translated, not predicted; the operator learns them
   from the server. That is deliberate (the server sniffs the real container and the client cannot), and it is
   why the form promises that one upload is corrected in one round.
5. **D-4 and D-6 are untouched by this package.** A pack can still be structurally valid and unplayable, and the
   server's 250-asset ceiling still exceeds the terminal's 60-clip budget. This form mitigates the *first* by
   naming missing roles and digits before the POST — it does **not** close D-4, because the authority is the
   server's validator (P0-2), a separate package.
6. **D-9 / F-5 (assets written before the row is committed) is untouched.** An orphaned directory after a failed
   commit is still possible, and reconciliation still does not exist.
7. **Nothing was deployed.** The change is not on the Ubuntu host and no container was rebuilt.

## 9. Governance and skill compliance (`.clinerules` §6)

| Item | Application |
|---|---|
| **Domains routed (§4)** | *Frontend UI / components / pages / forms* → `saas-frontend-ux.md` as adapted by Assessment §3, shared components (`frontend/components/ui/`), `frontend/lib/i18n.js`; *Backend API / service endpoints*, *Authentication, RBAC, permissions* and *Multi-tenant data* → read to establish the contract (§2), **not modified** |
| **Documents read this session** | `docs/governance/AMSDP_Docs_Index_V1.0.md`; `docs/implementation/AMSDP_P3A6_12_Published_Organisation_Voice_Pack_Readiness_Assessment_V1.0.md` §4–§5, §10; `docs/deployment/AMSDP_O_P3A6_13_…_V1.0.md` §15.3; `backend/organization/voice_packs.py`; `backend/organization/voice_pack_policy.py`; `frontend/lib/announcements/segments.js`; `frontend/lib/auth.js`; `frontend/components/ui/Alert.js`; `frontend/pages/voice-packs.js` |
| **Skills** | **None installed** in this workspace (verified previously: no `.clinerules/skills/`, `.claude/skills/` or repo `skills/`). Governance documents were used in their place, and **no skill use is claimed** (§3, §5) |
| **Non-negotiables applied** | Tenant scope from the token only — the body's `organization_id` comes from the session object, never from a draft field (§3, test 10); the UI gate is **not** the safety boundary — `require_permission("org.manage")` and `_scope_of(auth, …)` remain the authority (§3, test 2); no secret, token or credential written, logged or quoted; no audit-trail write of any kind; no schema change, so no migration was required or made; nothing claimed beyond what was executed (§7, §8) |
| **Evidence grades (§7)** | **IMPLEMENTED** (reachable from `/voice-packs` behind a capability) · **TESTED** (17/17 new; 1005/1007 suite; build exit 0; one negative control red then green) · **NOT VERIFIED** (no live POST, no browser, no independent artefact) · **NOT ACCEPTED** |
| **Documentation placement (§11)** | Report written to `docs/implementation/`; no document moved, renamed or deleted → **no migration-manifest entry**; no owner-controlled document modified |
| **Git (§14)** | Files staged **by explicit path**; `git diff --cached` inspected before commit; the owner's uncommitted public-website material and the untracked programme documents were **left untouched** and are enumerated in §12 |

## 10. Deviations and open items

1. **Deviation — the acceptance criterion is only half met.** P1-3 asked for a UI test *and* a manual browser run;
   only the test exists (§8.1–8.2). This is recorded as open, not as done.
2. **Deviation — the negative control was on the capability, not the digest.** `sha256Hex` is instead pinned
   against `node:crypto` across nine lengths — stronger than one mutation, but a different kind of evidence, and
   the report says which was performed.
3. **Open — the browser/201 run.** Needs a pack upload against `amsdp` (a business-data write) plus audio to
   upload. The natural next step is the existing built-in English clips, exactly as P3A6-12 §11 step 1 proposes.
4. **Open — D-5** (may a facility publish its own pack?) is still an unanswered PO decision; this package
   deliberately keeps approve/publish off the upload tab so it does not pre-empt the answer.
5. **Open — D-4 / P0-2** (server-side completeness rule) would make the client's completeness panel a courtesy
   rather than the only guard.
6. **Consistency item closed in this package.** `PackUploadForm` originally called `can('org.manage')` with one
   argument while the page called `can(UPLOAD_CAPABILITY, user)` with two. `can(perm, user)` derives the user from
   storage when it is omitted, so both worked — but they were **two questions**. The form now passes the user
   explicitly and test 16 pins the two-argument call on both sides.

## 11. Grade

**IMPLEMENTED · TESTED — NOT VERIFIED live · NOT ACCEPTED.**

`O-P3A6-15` / **D-3** is **closed for code**: `/voice-packs` now has an operator path that creates a draft pack,
and no `curl` is required to put a voice into the system. **P1-3** is **half satisfied**: the UI test exists, the
manual browser run does not. Two things would raise the grade, and both are named in §8 — a browser run that
creates one draft pack from the built-in clips and sees it listed, then the same run against the Ubuntu
deployment.

## 12. Publication

One commit under `.clinerules` §14, staging **by explicit path**: `frontend/lib/voice-pack-upload.js`,
`frontend/components/voice-packs/PackUploadForm.js`, `frontend/pages/voice-packs.js`, `frontend/lib/i18n.js`,
`frontend/tests/voice-pack-upload.test.mjs`, this report, register **§112** and Docs Index **Revision 158**.
`git diff --cached` was inspected before the commit.

The owner's uncommitted **public-website** material in `frontend/` (`AppShell.js`, `Alert.js`, `auth.js`,
`_app.js`, `index.js`, `components/public/`, `lib/public/`, `pages/public/`, `pages/login.js`,
`styles/public.css`, `tests/public-site.test.mjs`) and the untracked programme documents
(`docs/audit/AMSDP_Master_Programme_Reconciliation_Audit_V1.0.md`,
`docs/plan/AMSDP_Remaining_Work_Implementation_Plan_V1.0.md`,
`docs/implementation/AMSDP_PUBLIC_WEBSITE_IMPLEMENTATION_REPORT.md`) are **not** part of this package and were
left untouched. No document was added to a new folder, moved, renamed or deleted, so **no migration-manifest
entry is due** (§11). This report does not cite its own commit SHA; that is carried by register **§112** and Docs
Index **Revision 158**, and by the small follow-up commit that records it (§93 precedent).


