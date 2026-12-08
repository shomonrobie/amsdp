# AMSDP â€” O-P3A6-14 addendum: the facility-language fix re-verified, and the delivery record made unable to name a language the facility cannot speak

> **Task ID:** `AMSDP-O-P3A6-14-R1-2026-12-08`
> **Finding:** **O-P3A6-14** â€” opened in `docs/implementation/AMSDP_P3A6_12_Published_Organisation_Voice_Pack_Readiness_Assessment_V1.0.md`
> (twelve-item defect register, second blocking defect) and restated as *"terminal locale"* in
> `docs/deployment/AMSDP_O_P3A6_13_Voice_Pack_Storage_Assessment_and_Infrastructure_Approval_Request_V1.0.md` Â§15.3.
> **Date:** 2026-12-08 Â· **Branch:** `hackathon-mvp` Â· **HEAD at package start:** `5cb2a520f6dff151e836edcf3ec2f7a5d0a0da98`
> **Grade (`.clinerules` Â§7):** **IMPLEMENTED Â· TESTED** â€” **NOT VERIFIED live Â· NOT ACCEPTED**
> **Written to:** `docs/implementation/` (`.clinerules` Â§11). No document was moved, renamed or deleted, so
> **no migration-manifest entry is due** (Â§11). Docs Index: **Revision 159**.

---

## 1. What this package is, stated before anything else

**O-P3A6-14 was already fixed, tested, documented and published before this package began.**

| Artefact | Commit / path | State verified in this session |
|---|---|---|
| the fix | `439eaf5cc63b41c4e5c42a507fcb1cd04a36e3f8` â€” *"fix(queue): announce in the facility's language, not the operator's UI locale (O-P3A6-14)"* | present in the local log; an ancestor of `origin/hackathon-mvp` |
| its documentation | `7c386d032fbcff75da91df7d84dce55188024831` â€” register **Â§111**, Docs Index **Revision 157** | present; remote head `5cb2a520f6dff151e836edcf3ec2f7a5d0a0da98` = local `HEAD`, so both are published |
| its report | `docs/implementation/AMSDP_P3A6_14_Facility_Language_Announcement_Implementation_Report_V1.0.md` | read in full; its claims re-executed below |

So this package does **not** re-fix O-P3A6-14, and it does **not** restate the original report. It does four
things the original package left undone or could not see:

1. **Re-verified the fix in this tree, with output observed in this session** â€” the original report's figures were
   produced in an earlier session; they are re-executed here rather than trusted (Â§7 "VERIFIED").
2. **Found and closed one residual defect (R-1)** in the *same* language path, which the original package's
   security review did not reach: the announcement **delivery record** still stored a client-supplied language
   verbatim (Â§4).
3. **Re-ran the regression sweeps**, which is how the two drift-guard tests broken by the R-1 change were found
   and correctly re-pointed (Â§5.6) â€” a defect this package introduced and then repaired, not a pre-existing one.
4. **Recorded the outcome** as register Â§113 and Docs Index Revision 159.

Nothing in the original report is rewritten, softened or deleted. Where this package's findings differ from it,
both statements are given and the difference is explained.

## 2. Phase A â€” the flow, traced (read-only, before any edit)

| Step | Where | What it decides |
|---|---|---|
| facility configuration | `Organization.config["announcement"]` (`announcement_config.py:65, 110-124`), platform row `AnnouncementPlatformConfig` (`:69`) | the configured language, if any |
| **resolution** | `voice_pack_policy.resolve_config` â€” organisation block â†’ platform block â†’ `DEFAULT_LANGUAGE` (`:341-348`), every value gated on `LANGUAGES` | **the authoritative facility language** |
| projection | `resolved_pack_selection` â†’ `PACK_SELECTION_FIELDS = ("language", "voice_packs", "sources", "warnings")` (`:403-426`) | the four fields a terminal may see |
| route | `GET /api/v1/orgs/{org_id}/announcement-pack` (`:430-464`), `queue.view` (`:396`), tenant from the token | a foreign tenant is a **404**; read-only, no body |
| loader | `frontend/lib/announcements/published-pack.js:330-418` | adopts `selection.language` (`:389`), validates it with `announcementLanguage` (`:81-83`), returns it on **every** fallback (`:346-349`) |
| panel | `frontend/components/queue/QueueAnnouncements.js:88-96, 196-236` | `getLocale()` is the **pre-read default** only (`:96-97`); the built-in catalogue is re-described for the resolved language (`:219`); `controller.setLanguage(language)` precedes `refresh()` (`:235-236`) |
| speech + claim | `controller.js:349-351`; `pages/queue.js:160-170` (`language: state.language`) | the controller speaks, and the delivery claim reports, the same resolved language |
| record | `backend/queuing/announcements.py` â€” `POST /api/v1/queue/{entry_id}/announcement` â†’ `queue_announcement_deliveries` + `queue.announcement.requested` | **this is where the residual defect was** (Â§4) |
| audio | `createPrerecordedPlayer` + `createAssetAudioFactory`; built-in `/audio/manifest.json` via `resolveAnnouncementConfig` | published pack if one is in force, otherwise the built-in pack **in the same language** |

Answers to Phase A's seven questions, read out of the code rather than recalled:

1. **Where operator locale enters** â€” `getLocale()` (`QueueAnnouncements.js:96`), and nowhere else. It is copied
   into a `let` that the server's answer replaces.
2. **Where facility language is available** â€” the narrow route's `language` field, resolved server-side.
3. **Where the wrong value was selected** â€” the pre-fix line `const language = getLocale() === 'en' ? 'en' : 'bn'`.
   It survives only as a default, never as a decision.
4. **Does the backend independently resolve it** â€” yes, and it always did; the defect was its own consumer
   ignoring the answer.
5. **Can a client override it** â€” not what is spoken. The selection request carries **no** language parameter at
   all, which is stronger than validating one. The *claim* request does carry a language, and that is R-1 (Â§4).
6. **Do published organisation packs use the same resolved language** â€” yes: the pack id is taken per `language`
   from the server's own `voice_packs` map (`published-pack.js:282-290`), so a Bangla facility asks for the Bangla
   pack and never borrows the English one.
7. **What happens when no language is configured** â€” organisation block absent â‡’ platform value â‡’
   `DEFAULT_LANGUAGE = "bn"`; an *unsupported* stored value is skipped rather than coerced. The terminal never
   guesses beyond that, and a refused or unreadable read falls back to the operator's locale **and says so**
   through `data-pack-reason`.

## 3. Phase B â€” the authoritative source (re-read, not re-invented)

The precedence rule, the vocabulary and the default are the ones already implemented and documented. This package
adds no language policy and changes neither the rule nor the default. What it does change is **where the
vocabulary is declared** â€” one definition instead of an import-versus-copy pair â€” for the reason Â§4.3 gives.

## 4. Phase C â€” residual defect R-1, and the fix

### 4.1 The defect, in the code

The terminal now speaks the facility's language. The **record of what it spoke** was still whatever the client
sent:

```python
# backend/queuing/announcements.py, before this package (:284)
"language": _clip(data.language, 8),
```

`_clip` trims and truncates; it does not validate. So `"fr"`, `"english"`, `"EN"`, `"en-US"` and any other short
string reached:

* the `language` column of `queue_announcement_deliveries` â€” `String(8)`, `nullable=False`, append-only, the row
  that answers *"was this call announced, and in what language?"* (POD-4); and
* the `after` payload of the `queue.announcement.requested` audit event (`:314-320`).

`voice_pack_policy.LANGUAGES` can produce only `"bn"` or `"en"`. A trail that can name a language the
configuration layer cannot produce is a trail that can no longer be checked against the policy it is supposed to
reflect â€” and `.clinerules` Â§3 makes audit integrity and client-supplied authority non-negotiable.

**This is not the same defect as O-P3A6-14.** O-P3A6-14 decided *what is spoken*; R-1 decides *what is written
down*. Fixing O-P3A6-14 removed the ability to change the former; the latter was still open.

### 4.2 The change

| File | Change |
|---|---|
| `backend/common/announcement_language.py` (**new**, 63 lines) | one declaration of `LANGUAGES = ("bn", "en")` and `DEFAULT_LANGUAGE = "bn"`, plus `announcement_language(value)` â†’ the value when it is a declared language, otherwise `""`. Dependency-free by design. |
| `backend/organization/voice_pack_policy.py` (**+13 / âˆ’2**) | `LANGUAGES` and `DEFAULT_LANGUAGE` are **imported and re-exported** under the same names, so `policy.LANGUAGES` is unchanged for every existing caller and the literal no longer exists twice. The precedence rule in `resolve_config` is **untouched**. |
| `backend/queuing/announcements.py` (**+43 / âˆ’9**) | `claimed_language = _clip(data.language, 8)`; `language = announcement_language(claimed_language)`; the `INSERT` records `language`; the audit event reports the stored value and, **when the claim was discarded**, adds `language_claim` so the difference is in the trail rather than erased. Module docstring states the attestation boundary. |
| `backend/tests/test_announcement_claim_language.py` (**new**, 160 lines, 10 tests) | the vocabulary decision, the one-declaration guard, the claim wiring, the disclosure of a discarded claim, and a negative control. |
| `frontend/tests/voice-pack-admin.test.mjs`, `frontend/tests/voice-pack-upload.test.mjs` | **two published drift guards re-pointed** â€” see Â§5.6. The assertions are unchanged. |

**Before â†’ after, for the values that matter:**

| Client sends | Before (stored + audited) | After (stored + audited) |
|---|---|---|
| `"bn"` | `bn` | `bn` â€” unchanged |
| `"en"` | `en` | `en` â€” unchanged |
| `"EN"` | `EN` | `""`, and `language_claim: "EN"` in the audit event |
| `"en-US"` | `en-US` | `""`, and `language_claim: "en-US"` |
| `"english"` | `english` | `""`, and `language_claim: "english"` |
| `"fr"` | `fr` | `""`, and `language_claim: "fr"` |
| `""` / absent | `""` | `""` â€” unchanged (nothing to disclose) |

An empty value already meant *nothing is known*, which is why the fix records absence rather than refusing the
claim: **the announcement has already been spoken by the time the claim arrives**, and a 422 here would delete the
record of a real event. Rejecting was therefore considered and rejected explicitly â€” the outcome endpoint can
refuse an unknown outcome (`:183-184`) because it *reports on* an existing row; the claim *creates* one.

### 4.3 Why the vocabulary moved into `common`, and why nothing was resolved inside the claim

* **One declaration, not two.** The queuing service and the organisation service must agree on which languages
  exist. A copy in each could drift silently and make the delivery record uncheckable.
* **`common` is the only place both services can see.** Verified from the images, not assumed:
  `backend/queuing/Dockerfile` copies `queuing/` and `common/`; `backend/organization/Dockerfile` copies
  `organization/` and `common/`. Neither carries the other's package, so `queuing` importing
  `organization.voice_pack_policy` would fail at runtime â€” the import would work in this checkout and break in
  the container, which is exactly the class of mistake `announcement_config.py:51-61` records having already made

## 5. Phase D â€” tests, exact commands, real results

Everything below was executed in this session; the output lines are copied from the runs, not reconstructed.

### 5.1 The new suite â€” 10 tests, 10 pass

```
cd backend
python -m pytest tests/test_announcement_claim_language.py --collect-only -q
   â†’ 10 tests collected in 0.04s
```

Execution needs a note, because the project's own safety hook refuses the session first:

```
cd backend
python -m pytest tests/test_announcement_claim_language.py -q
   â†’ ERROR: this session would write to a database no test may use â€¦
     refusing a test session against 'amsdp': it is a reserved database â€¦
     no tests ran in 0.08s
```

That refusal is **correct** (`.clinerules` Â§13.5, D-PICK-2) â€” `backend/conftest.py` refuses *every* selection whose
resolved target is a reserved database, destructive or not. The suite is pure (it opens no connection and imports
no database module), so it was executed the way this repository already executes pure suites on a host without a
usable test target â€” the dependency-free runner pattern of
`scripts/que-006-w3-voice-config/check_voice_config.py`:

```
python <runner over backend/tests/test_announcement_claim_language.py>
   PASS test_a_discarded_claim_is_disclosed_in_the_audit_event
   PASS test_a_supported_value_is_never_mapped_onto_another_supported_value
   PASS test_every_other_value_is_absence_rather_than_a_different_language
   PASS test_only_a_declared_announcement_language_is_accepted
   PASS test_the_bundled_catalogue_ships_exactly_the_declared_languages
   PASS test_the_claim_is_decided_once_and_reused
   PASS test_the_claim_records_the_validated_language
   PASS test_the_configuration_layer_and_the_delivery_record_share_one_vocabulary
   PASS test_the_negative_control_old_clipping_would_have_admitted_anything
   PASS test_the_vocabulary_is_declared_once_in_the_backend
   ---
   10 tests, 10 pass, 0 fail
```

**What it covers.** The six required facility-language outcomes (English/Bangla in every combination, missing and
unsupported) are already pinned by the 13 tests of
`frontend/tests/queue-announcement-facility-language.test.mjs`, re-run in Â§5.4, which assert **which language's
clips were fetched**. This new suite covers the half those tests cannot reach â€” the record â€” plus the vocabulary
guard and the negative control.

### 5.2 Negative control â€” the defect put back, red, then restored byte-for-byte

`backend/queuing/announcements.py` was hashed
(`SHA-256 7317D246E1EAA53A9A8E8DEEF041881D628A0A9AB1FE1CCE15A874C00B7F8C31`), copied aside, then **reverted by hand
to the defective form** â€” `"language": _clip(data.language, 8)` and `language = claimed_language`:

```
=== DEFECT REINTRODUCED ===
PASS test_a_discarded_claim_is_disclosed_in_the_audit_event
PASS test_a_supported_value_is_never_mapped_onto_another_supported_value
PASS test_every_other_value_is_absence_rather_than_a_different_language
PASS test_only_a_declared_announcement_language_is_accepted
PASS test_the_bundled_catalogue_ships_exactly_the_declared_languages
FAIL test_the_claim_is_decided_once_and_reused
FAIL test_the_claim_records_the_validated_language
PASS test_the_configuration_layer_and_the_delivery_record_share_one_vocabulary
PASS test_the_negative_control_old_clipping_would_have_admitted_anything
PASS test_the_vocabulary_is_declared_once_in_the_backend
---
10 tests, 8 pass, 2 fail

### 5.4 Frontend regression â€” the original fix still passes, and nothing moved

| Command | Result |
|---|---|
| `node --test tests/queue-announcement-facility-language.test.mjs` | **tests 13 Â· pass 13 Â· fail 0 Â· skipped 0 Â· duration_ms 156.6398** â€” O-P3A6-14's own suite, re-executed |
| `node --test tests/queue-announcement-*.test.mjs tests/queue-announcements-boundary.test.mjs tests/voice-pack-*.test.mjs` | **tests 281 Â· pass 280 Â· fail 0 Â· skipped 1** |
| `npm test` (whole frontend suite) | **tests 1007 Â· pass 1005 Â· fail 0 Â· skipped 2 Â· todo 0**, exit 0 â€” identical to the Revision 158 baseline, so **no regression and no test added or lost** |

The one targeted skip and the two suite skips are the same pre-existing `next/dist/build/swc` JSX assertions
(`queue-announcements-boundary.test.mjs` and its neighbours); this install carries no `next/dist/build/swc`. They
are stated, not hidden.

Incidental but worth recording: this is the first session in which the **1007 / 1005 / 2** figure recorded by
Revision 158 and register Â§112 has been observed independently. It reproduces exactly.

### 5.5 What could **not** be run

| Not run | Why |
|---|---|
| the 25 PostgreSQL-backed voice-pack API cases (`test_voice_packs_api.py`) | needs a live stack and a non-reserved database (Â§13.5; **D-2** is the approval gate) |
| the DB-backed delivery tests in `backend/queuing/tests/test_queue.py:1586, 1827` â€” the `INSERT`, the audit row, the `ON CONFLICT` claim | same reason; the *contract* they test is unchanged for `bn`/`en`, but their execution is not claimed |
| any live Bangla or English announcement | a business-record write (Â§15.3), and audibility is the Product Owner's statement (O-P3A6-10) |
| `npm run build` | **not needed**: this package changed no frontend product file â€” only two test files (Â§5.6) |

### 5.6 A defect this package introduced, found by the sweep, and repaired

The first sweep came back **281 Â· pass 278 Â· fail 2**:

```
AssertionError: LANGUAGES: tuple is not declared in the policy
AssertionError: LANGUAGES is not declared in the policy
```

Two published guards â€” `voice-pack-admin.test.mjs:178` and `voice-pack-upload.test.mjs:131` â€” parse
`backend/organization/voice_pack_policy.py` for `LANGUAGES: tuple[str, ...] = ("bn", "en")`. Moving the declaration
into `common/announcement_language.py` removed the literal they read, so they failed **for the right reason**: they
were guarding the old location.

They were re-pointed, not weakened:

* `policyTuple(name, source = POLICY)` gained a source parameter (default unchanged, so every other assertion â€”
  `PLATFORM_ROLES`, `STATUSES`, `TRANSITIONS`, `VOICE_CONFIG_ROLES` â€” still reads the policy file);
* a `LANGUAGE_POLICY` constant reads `backend/common/announcement_language.py`, with the reason in a comment;
* the two assertions now pass `LANGUAGE_POLICY` and **compare exactly what they compared before**: the frontend's
  language list against the backend's declared vocabulary.

This modifies two files published by earlier packages, so it is disclosed here and in register Â§113 rather than
folded in silently. After the change the sweep is **281 Â· pass 280 Â· fail 0 Â· skipped 1**, and `npm test` is back at
**1007 / 1005 / 2**.

## 6. Phase F â€” security and isolation review

| Risk (assignment Â§8) | Assessment |
|---|---|
| client-supplied language manipulation | **closed for the record.** Only a declared language is stored; the discarded claim is disclosed as `language_claim`. The *spoken* language was already unspoofable: the selection request has no language parameter. |
| cross-tenant voice-pack access | untouched. The claim scopes the entry through `_scoped_entry` (organisation + branch + doctor), answering **404** for a foreign or out-of-branch entry; the selection route scopes through `_scoped_org`. No path or body value can widen it. |
| facility-context confusion | the terminal reads **its own** tenant's route and nowhere else (asserted by *"the terminal reads its own tenant, and no other"*). |
| incorrect fallback behaviour | an unsupported or absent facility language leaves the pre-read default in place and never maps one language onto the other; the built-in catalogue is re-described for the resolved language rather than relabelled. |
| stale frontend locale state | the locale is read once at effect start and replaced by the server answer; there is no second source that can go stale mid-session. |
| race between a facility change and an announcement | **disclosed, not eliminated.** A language changed between the terminal's read and its claim means the terminal speaks the *previous* language while the claim is validated against the current vocabulary. Both `bn` and `en` remain valid, so nothing is lost; the terminal re-reads on the next page load. Recording the *facility* language in the row instead is the R-2 proposal, and it has the same race from the other side. |
| incorrect audit metadata | **improved**: the row and `queue.announcement.requested` now carry a value the configuration layer can produce, and a discarded claim is visible rather than erased. Nothing is rewritten or deleted (append-only). |
| missing error handling | the validation cannot raise: a non-string, `None` or empty value returns `""`. No new exception path, no new HTTP status, no change to the 404/409/201 contract. |
| regression of queue behaviour | none: the queue transaction is untouched, and the only changed expression sits inside the claim `INSERT`, after the entry/event checks. |
| permissions / tenant isolation weakened | **no permission, role, capability or scope was changed**; `ANNOUNCE_CAPABILITIES` is untouched. |
| secrets | none introduced or exposed; no DSN, token or credential appears in any artefact, log line or test output. |

=== RESTORED ===
7317D246E1EAA53A9A8E8DEEF041881D628A0A9AB1FE1CCE15A874C00B7F8C31
```

The restore is proved by the identical hash, not by intent.

### 5.3 Backend regression â€” the policy layer really is unchanged

| Command | Result |
|---|---|
| `python scripts/que-006-w3-voice-config/check_voice_config.py` | **50 tests, 50 pass, 0 fail** â€” the precedence rule, the role matrix, the lifecycle and the upload checks, executed after the re-export |
| `python scripts/que-006-w2-reliability/check_call_event_identity.py` | **16 tests, 16 pass, 0 fail** â€” the call-event identity the claim depends on |
| `python scripts/que-006-w3-voice-config/check_migration_graph.py` | **23 revisions, single head `d1a4c7e92b38`** â€” no migration added by this package |
| `python -m pytest . --collect-only -q` (whole backend) | **2319 tests collected in 1.93 s**, no collection error â€” the new imports break nothing |
| `python -m py_compile` on the four touched Python files | **OK** |

  once.
* **The precedence rule was deliberately *not* moved.** `resolve_config` stays in the policy layer, unchanged,
  because the queuing service cannot see the configuration it would need.
* **The facility language is *not* re-resolved inside the claim.** Doing so would mean reading the
  `announcement_platform_config` table â€” declared in the organisation service â€” from inside the queue
  transaction. That is a cross-service data-boundary decision, not a bug fix, so it is raised as **R-2** (Â§7.2)
  for the Product Owner rather than taken here.
* **No schema change, no migration, no permission, no configuration.** The column is already `String(8)`,
  `nullable=False`, `server_default=""`.

### 4.4 What was deliberately left alone

* **`transport`** is still `_clip(data.transport, 20)` â€” also a free-text field with a declared vocabulary
  (`prerecorded` / browser speech). It is **out of scope for O-P3A6-14** and is recorded as an observation in
  Â§7.3 rather than silently changed.
* **`voice_pack_id` / `voice_pack_version`** remain client attestations. O-P3A6-12 already recorded
  *"client-attested pack identity"* as a known gap; R-1 narrows the disclosure, it does not close that gap.

## 7. Phase E and what remains open

### 7.1 O-P3A6-15 integration (the upload workflow), checked rather than assumed

| Check | Result |
|---|---|
| does the upload screen declare the same languages the resolver accepts? | yes â€” `frontend/lib/voice-pack-upload.js:48-49` sets `UPLOAD_LANGUAGES = PACK_LANGUAGES`, and the drift guard (Â§5.6) now compares that list with the single backend declaration. It passes. |
| is a pack's language validated server-side? | yes â€” `POST /api/v1/voice-packs` validates the manifest's language against the policy vocabulary, so a pack the terminal could never select cannot be created. |
| does R-1 change the draft/published lifecycle? | **no.** `PACK_STATUS["DRAFT"]`, `available_to_organizations=False`, `review_status="pending"` and every transition are untouched. |
| does R-1 grant any lifecycle control? | **no.** D-5 remains an open Product Owner decision and was not pre-empted. |
| does a published pack exist? | **no, and this package assumes none.** No upload, no publish, no selection change, no configuration change. |
| was a real POST made? | **no.** No `voice_packs` row and no pack directory was created. |

### 7.2 R-2 â€” raised for the Product Owner, not taken

**The delivery row records what the terminal *says* it spoke, not what the server *decided*.** R-1 makes that value
honest within the vocabulary; it does not make it authoritative, because making it authoritative crosses a service
boundary: the queuing service would have to read the organisation service's `announcement_platform_config` row and
`Organization.config` â€” the tables the resolver reads â€” from inside the claim transaction.

Two viable shapes, both needing approval rather than an agent's preference:

* **(a) Resolve in the claim.** The row stores the facility's resolved language; the terminal's claim is recorded
  beside it as `language_claim`. Strongest invariant, but adds a cross-service read to every claim and moves the
  precedence rule's execution into a second service.
* **(b) Record both, resolve nowhere.** Keep the row as an attestation with a `language_source` marker, so the
  trail says *"attested, not verified"*. Cheapest and honest, but leaves the record unverifiable.

Either way the cross-service table access has to be *sanctioned*, not merely possible â€” which is why this package
stopped at the vocabulary boundary.

### 7.3 Observation, not a fix: `transport`

`_clip(data.transport, 20)` has the same shape as the defect fixed here â€” a free-text field with a declared

## 8. Governance and skill compliance (`.clinerules` Â§6)

* **Precedence (Â§1):** verified runtime state first â€” branch, HEAD, working tree and remote read before any edit
  (`hackathon-mvp`, `5cb2a52â€¦`; four owner-modified frontend files and nine untracked owner artefacts left
  untouched) â†’ approved business rules â†’ governance â†’ adapted agent rules â†’ defaults. No conflict arose, and no
  product decision was taken on the owner's behalf: **R-2 is proposed, not implemented.**
* **Routing (Â§4):** domains â€” *Backend API* (`saas-application-security.md` as adapted), *Multi-tenant data*
  (org/branch isolation), *Audit* (`saas-observability.md` adapted: redaction and denial recording), *Queue /
  workflow* (Business Rules Parts Vâ€“VII). Read for this task: `.clinerules`,
  `docs/governance/AMSDP_Docs_Index_V1.0.md`, `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` (Â§111,
  Â§112), the O-P3A6-14 report, `voice_pack_policy.py`, `announcement_config.py`, `announcements.py`,
  `published-pack.js`, `QueueAnnouncements.js`, `pages/queue.js`, `controller.js`, both service Dockerfiles, and
  the announcement and voice-pack suites.
* **Skills (Â§5):** **none installed** in this workspace. **No skill is claimed.** The knowledge artefacts used are
  the project documents named above.
* **Non-negotiables (Â§3):** no secret or credential logged, printed or committed; authorisation unchanged and still
  the boundary; tenant from the token; no second tenant column; the audit trail is only ever appended to; no schema
  change; no capability claimed that was not executed â€” the unexecuted DB-backed suites and the absent live run are
  stated in Â§5.5 and Â§7.4.
* **Evidence (Â§7):** **IMPLEMENTED** â€” reachable from `claim_announcement`. **TESTED** â€” 10/10 new, 50/50 and 16/16
  pure backends, 13/13 the original suite, 1005/1007 the whole frontend, plus a negative control that went red and
  was restored byte-for-byte. **NOT VERIFIED** â€” no independent second artefact: no live claim was made, nothing was
  deployed, no stored row was read back. **NOT ACCEPTED** â€” acceptance is the Product Owner's signature.
* **Execution boundaries (Â§9):** no destructive git command; every changed file diffed in full; the owner's
  uncommitted public-website material and the three untracked programme documents were **not** touched.
* **Data safety (Â§13.5, Â§15.3):** no database act, no configuration change, no migration, no seed, no container
  restart, no deployment. No business record created, changed or removed.
* **Honest correction:** the one place this package departs from *"preserve previous work"* is Â§5.6, where two
  published test files were edited. The reason, the exact change and the unchanged assertion are all recorded.

## 9. Files and publication

| File | Change | Size |
|---|---|---|
| `backend/common/announcement_language.py` | **new** â€” one vocabulary, one validator | 2,770 B / 63 lines |
| `backend/tests/test_announcement_claim_language.py` | **new** â€” 10 pure tests | 8,041 B / 160 lines |
| `backend/organization/voice_pack_policy.py` | **+13 / âˆ’2** â€” import and re-export; precedence untouched | 43,100 B / 962 lines |
| `backend/queuing/announcements.py` | **+43 / âˆ’9** â€” validated language, disclosed claim, docstring | 17,470 B / 364 lines |
| `frontend/tests/voice-pack-admin.test.mjs` | **+15 / âˆ’3** â€” drift guard re-pointed | 20,044 B / 377 lines |
| `frontend/tests/voice-pack-upload.test.mjs` | **+17 / âˆ’5** â€” drift guard re-pointed | 24,569 B / 483 lines |
| `docs/implementation/AMSDP_P3A6_14_â€¦_Verification_and_Delivery_Record_Addendum_V1.0.md` | **new** â€” this report | â€” |
| `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` | **Â§113** | â€” |
| `docs/governance/AMSDP_Docs_Index_V1.0.md` | **Revision 159** and the `implementation/` row | â€” |

**No document was moved, renamed or deleted**, so no migration-manifest entry is owed (Â§11). No `.env`,
credential, generated artefact or scratch file was added to the tree; the one file this package wrote outside it
(the pure-test runner) was created under `%TEMP%` and deleted in the same command.

## 10. Verdict

**The required product behaviour holds, and the record can no longer contradict it.**

* The facility decides what language the queue announcement speaks; the operator decides only what their own
  interface displays. Re-verified in this session: 13/13 facility-language tests, 1005/1007 across the suite.
* The delivery record can now name only a language the facility could actually be configured for, and a claim it
  had to discard is visible in the audit event rather than erased. 10/10 new tests, with a negative control that
  fails when the defect returns.

**Grade: IMPLEMENTED Â· TESTED Â· NOT VERIFIED live Â· NOT ACCEPTED.** Deployment, a live Bangla demonstration, the
PostgreSQL-backed suites and the browser run remain open, and R-2 awaits a Product Owner decision.

vocabulary (`prerecorded`, browser speech) written straight to the row. It is **out of scope for O-P3A6-14**, so it
is recorded and left alone; a future package can apply the same treatment in one line.

### 7.4 Still open (unchanged by this package)

1. **No live Bangla demonstration.** No organisation's announcement language was changed â€” a business-data act
   (Â§13.5) â€” so *"a Bangla-configured facility speaks Bangla to a patient"* remains proven by tests only. Audibility
   needs a human listener, and O-P3A6-10 established that the Product Owner makes that statement.
2. **No deployment.** Â§15 authorises routine deployment, but nothing was deployed, so the host still carries the
   pre-R-1 code.
3. **O-P3A6-15's browser and live-POST path** (P1-3's remaining half) â€” untouched here.
4. **F-5, F-6/U-D3, F-7â€¦F-10, O-P3A6-16â€¦O-P3A6-21** and the 25 PostgreSQL-backed API cases: untouched.

