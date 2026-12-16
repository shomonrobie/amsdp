# AMSDP — `VS-12` Provider-Independent Contact Verification and Notification Adapter — Implementation Report V1.0

**Date written:** 16 December 2026
**Branch:** `hackathon-mvp`
**Authority:** Product Owner standing authorisation `AMSDP-PO-STANDING-VS05-16-AUTH-01`; Task List §6 VS-12 (P1–P13)
**Status:** `VS-12` **`IMPLEMENTED · TESTED — READY FOR PO REVIEW`**; **not `VERIFIED`**, **not `ACCEPTED`**
**Scope note:** `GATE-MSG` and `GATE-CRED` are **unpassed** — no verification provider is selected and no
credential exists. Per VS-12 §P6 the deliverable is therefore *the interface, the channel configuration, the
shared challenge state machine and the "unconfigured" path*. Nothing here sends a message through any provider,
and no vendor is named anywhere in the code.

---

## 1. What was delivered

### 1.1 The provider-independent channel layer — `backend/common/verification/channels.py` (new)

One interface, `VerificationChannel`, with `send(destination=…, code=…) -> DeliveryResult`, plus the
configuration vocabulary Architecture §I.5 fixes and nothing else:

| Channel | Ships | Configured when | Behaviour with no configuration |
|---|---|---|---|
| `disabled` | yes — the **default** | never | `DeliveryResult(ok=False, error="channel_not_configured")` |
| `console` | yes — **development only** | `AMSDP_ENV=development` | outside `development` it is a **startup error** (`ChannelConfigError`) |
| `smtp` | yes — the first concrete e-mail channel (**the MVP alternative**, `POB-15`) | `AMSDP_SMTP_HOST` **and** `AMSDP_SMTP_FROM` present | reports `smtp_relay_not_configured`; selecting it without them is a startup error |
| `http_api` | the **slot only** — no adapter | never in this build | selecting it is a startup error: "SMS provider selection is open (POB-15)" |

Three properties worth naming:

- **The channel is chosen by configuration, never by a request** (Architecture §I.3). No route takes a channel
  argument; `resolve_channel()` reads `AMSDP_VERIFICATION_CHANNEL` only.
- **The console channel never prints a code.** It appends the delivery to an in-process sink and logs only a
  reference. A "console channel" that writes codes to the log would be the exact failure VS-12 §P7.5 forbids.
- **The SMS provider is not invented.** `HttpApiSmsChannel` states the absence
  (`unavailable_reason() = "sms_provider_not_selected"`) instead of guessing at a gateway contract.

`channel_status()` reports the three `POB-15` facts separately — `preferred_channel: "sms"`,
`mvp_alternative: "email"`, and whether anything is actually configured — so no screen can collapse
"preferred" into "available" (Architecture §I.3.1).

`assert_channel_coherent()` is the startup check Architecture §I.3 asks for; `patient/main.py` calls it once at
import, so an incoherent configuration refuses to start rather than failing per request. The default
(`disabled`) is coherent and starts.

### 1.2 The shared challenge state machine — `backend/common/verification/challenges.py` (new)

One table (`account_verification_challenges`), one state machine, two owner namespaces (`staff` | `patient`),
exactly as Architecture §I.3 specifies — including the two database facts it makes non-negotiable:

- `ck_challenge_one_owner` — exactly one of `staff_user_id` / `patient_account_id` is populated and it matches
  `owner_kind`. A `CHECK`, not a convention.
- `uq_challenge_live_owner` — a partial unique index over
  `(owner_kind, COALESCE(staff_user_id, patient_account_id), purpose) WHERE consumed_at IS NULL AND
  superseded_at IS NULL`. The **owner namespace leads the key**, so a staff id and a patient id that happen to
  be the same string can never collide.

**The shared state vocabulary**, exported once and used by every consumer:
`unverified` · `pending` · `verified` · `rejected` · `expired`. `state_for()` answers it for one owner and
purpose; `rejected` is a property of a request, never of an owner.

**What is guaranteed, and where it is enforced**

| Property | How |
|---|---|
| Code never stored in clear | generated here (`secrets.randbelow`, 6 digits), stored as `sha256(salt:code)` with a per-challenge 32-hex salt |
| Constant-time comparison | `hmac.compare_digest` in `code_matches()` |
| Single use | `consumed_at` is set once and never cleared; a second exchange answers `409 CHALLENGE_ALREADY_CONSUMED` |
| TTL bounded | `expires_at = sent_at + AMSDP_VERIFICATION_TTL_MINUTES` (default 1440); past it → `410 CHALLENGE_EXPIRED` |
| A superseded challenge is expired | `superseded_at` set on resend → `410 CHALLENGE_EXPIRED` |
| Bounded attempts | `max_attempts` (default 5) → `429 CHALLENGE_ATTEMPTS_EXCEEDED` |
| A code proves *that* destination only | the presented contact is re-hashed and compared; a changed contact supersedes the challenge → `409 CONTACT_CHANGED` |
| No full contact anywhere | a row holds `destination_masked` (`017****1234`, `a***@e***.com`) and a peppered `destination_hash` only |
| Throttling per contact **and** per principal | `common.rate_limit.hit` in the durable `tracking_rate_buckets`: 3 starts / 600 s / contact, 10 starts / 3600 s / principal, 20 confirms / 900 s / contact |
| Every event audited | `verification.challenge.issued`, `.channel.unavailable`, `.delivery.failed`, `.confirm.verified`, `.confirm.refused` — each carrying the mask, the reason and the state, never the code or the contact |

**Refusal order** is the Architecture §I.3 order: consumed → superseded/expired → attempts exhausted → wrong
code → contact changed. A send failure is **not** a verification: the channel is asked *before* the row is
written, so a failed delivery leaves no challenge and no verified state, and records
`verification.delivery.failed` once.

### 1.3 The patient plane's routes — `backend/patient/verification.py` (new)

Registered in `backend/patient/main.py` (lines 43–51), after the VS-08 routers, with
`assert_channel_coherent()` immediately before it.

| Endpoint | Authentication | What it does |
|---|---|---|
| `GET /api/v1/verification/channel` | none (non-disclosing) | `channel_status()`: channel name, `configured`, `reason`, TTL, the two `POB-15` facts. A screen can say plainly that no message will be sent |
| `POST /api/v1/self/verification/challenges` | the account's own password (same credential step as `/api/v1/self/login`) | issues a challenge to the account's own identifier; **`202`** with `state: pending`, masked destination, `expires_at`; `503 CHANNEL_NOT_CONFIGURED` when no channel is configured; `429 RATE_LIMITED` when the budget is spent; `409 ALREADY_VERIFIED` once verified |
| `POST /api/v1/self/verification/challenges/confirm` | the code | **`200`** `state: verified`, writes `patient_accounts.contact_verified_at` and moves `pending_verification` → `pending_patient_link`; refusals `400 INVALID_CODE` / `409 CHALLENGE_ALREADY_CONSUMED` / `409 CONTACT_CHANGED` / `410 CHALLENGE_EXPIRED` / `429 CHALLENGE_ATTEMPTS_EXCEEDED` |

Three deliberate limits, each visible in the code:

- **Completion writes nothing further.** Linkage to a patient record (`patient_id`, `patient_link_confirmed_at`,
  `patient_link_source`) stays the staff-confirmed step of VS-08; `contact_verified_at` keeps exactly one
  writer for this plane.
- **No enumeration.** An unknown mobile and a wrong password both answer `401 invalid credentials`; an unknown
  contact and a wrong code both answer `400 INVALID_CODE`. Neither route ever says whether a number is
  registered.
- **No account with an unverified contact can be marked verified by a refusal path**: every refusal commits its
  audit row (and its attempt counter) and leaves `contact_verified_at` NULL.

### 1.4 Schema and test support

- `backend/common/models.py` — `AccountVerificationChallenge` (`account_verification_challenges`), the two
  `CHECK` constraints and the two indexes, placed after `PlatformSupportGrant`.
- `backend/alembic/versions/f4b2d8e6a1c9_add_account_verification_challenges.py` — **new**, forward-only,
  idempotent, `down_revision = "d7c1e9f4a2b6"` (VS-11).
- `backend/tests/amsdp_test_support.py` — `purge_org` deletes the organisation's verification challenges
  **before** the `patient_accounts` rows they reference (the FK would otherwise refuse the account delete),
  and still preserves `audit_events`.
- `backend/tests/verification_channel_contract.py` — **new**, the reusable contract suite (VS-12 §P7.4).
- `backend/tests/test_announcement_delivery_reference_contract.py` and
  `backend/tests/test_schedule_request_contract.py` — Alembic head pins moved to `f4b2d8e6a1c9`.

---

## 2. Acceptance criteria — evidence

All 37 tests live in `backend/tests/test_vs12_verification_adapter.py`; the contract checks they share live in
`backend/tests/verification_channel_contract.py`. They run against PostgreSQL `amsdp_test` with the real
`patient` app. No test performs a network call: the configured path is the development `console` channel
(an in-process sink) and an injected SMTP transport.

| # | Criterion (Task List §6 VS-12 §P7) | Test(s) | Result |
|---|---|---|---|
| 1 | With no channel configured the flow returns an explicit non-success result and **no** verification record becomes `verified` | `test_no_channel_configured_returns_explicit_non_success_and_nothing_is_verified` | passed |
| 2 | A verification artefact is single use and expires; a replay is refused and audited | `test_a_code_is_single_use_and_a_replay_is_refused_and_audited`; `test_a_resend_supersedes_the_previous_challenge`; `test_attempts_are_bounded_then_the_challenge_refuses` | passed |
| 3 | An expired artefact cannot be exchanged for a verified state | `test_an_expired_challenge_cannot_be_exchanged_for_verified` | passed |
| 4 | Every adapter implementation is exercised through the same contract suite | `TestDisabledChannelContract`, `TestConsoleChannelContract`, `TestSmtpChannelUnconfiguredContract`, `TestSmtpChannelConfiguredContract`, `TestHttpApiSmsChannelContract` (each inherits the five checks of `VerificationChannelContract`) | passed |
| 5 | No verification code, full phone number or full e-mail address appears in any log line | `test_no_code_or_full_contact_appears_in_logs_challenges_or_audit`; the contract's `test_no_log_line_carries_the_code_or_the_full_destination` | passed |

Beyond the five criteria the suite also pins, and each is a named test: the database ownership facts
(`test_the_database_enforces_one_owner_and_one_live_challenge`), the absence of an enumeration oracle
(`test_an_unknown_contact_and_a_wrong_password_answer_identically`), the configuration matrix and startup
refusal (`test_the_channel_is_chosen_by_configuration_and_refuses_to_start_when_incoherent`), that the e-mail
code appears only in the message body (`test_the_configured_smtp_channel_puts_the_code_only_in_the_message_body`),
per-contact throttling (`test_throttling_refuses_the_fourth_request_and_audits_it`) and that the same state
machine serves a staff-owned challenge (`test_a_staff_owned_challenge_runs_through_the_same_state_machine`).

Two facts about the assertions, so a reader does not mistake their shape:

- `purge_org` preserves `audit_events` (append-only, `.clinerules` §3), so audit assertions are scoped by
  `target_id` (the challenge id) or by the acting account — never an exact set and never `[-1]`.
- Each test uses a **fresh mobile number**, because the throttling buckets are durable rows keyed by the
  contact hash; a fixed number would exhaust its own budget across runs.

## 3. Migration (`GATE-MIG` on `amsdp_test` only)

`backend/alembic/versions/f4b2d8e6a1c9_add_account_verification_challenges.py` — forward-only, idempotent,
`down_revision = "d7c1e9f4a2b6"` (VS-11). Creates `account_verification_challenges` with
`ck_challenge_one_owner` and `ck_challenge_attempts`, the partial unique index `uq_challenge_live_owner`
(raw `CREATE UNIQUE INDEX IF NOT EXISTS … WHERE consumed_at IS NULL AND superseded_at IS NULL`) and
`idx_challenge_org`. No existing row is read or rewritten.

Applied to **`amsdp_test` only**, as `d7c1e9f4a2b6 -> f4b2d8e6a1c9`, and read back through the least-privilege
runner on 16 December 2026:

- `amsdp_test` → `f4b2d8e6a1c9` (`role = amsdp_test_runner`)
- `amsdp` → `d1a4c7e92b38` (**unchanged** — no migration was run against the development database)

The runner role `amsdp_test_runner` holds DML only, so the DDL step ran through the documented `-DbUser amsdp`
fallback of `_tools/amsdp_test_db_env.ps1` — the same route VS-11's migration took. That script then refuses
its own least-privilege probe for the privileged role (exit 3, expected); the migration itself had already
completed, which the read-back above confirms.

The two Alembic-head contract modules were re-pinned to `f4b2d8e6a1c9` and pass (§5).

## 4. Files changed

| File | Change |
|---|---|
| `backend/common/verification/__init__.py` | **new** — the package surface; re-exports the channel layer, the state machine and the state words |
| `backend/common/verification/channels.py` | **new** — `VerificationChannel`, `DeliveryResult`, `disabled` / `console` / `smtp` / `http_api` slot, `resolve_channel`, `assert_channel_coherent`, `channel_status` |
| `backend/common/verification/challenges.py` | **new** — the shared challenge state machine: masking, peppered destination hash, salted code hash, constant-time compare, issue, confirm, `state_for`, throttling, audit |
| `backend/patient/verification.py` | **new** — the three patient-plane routes and their uniform, non-disclosing refusals |
| `backend/patient/main.py` | router imported and registered; `assert_channel_coherent()` called once at import |
| `backend/common/models.py` | `AccountVerificationChallenge` (`account_verification_challenges`), +68 lines |
| `backend/alembic/versions/f4b2d8e6a1c9_add_account_verification_challenges.py` | **new** — forward-only, idempotent migration |
| `backend/tests/test_vs12_verification_adapter.py` | **new** — 37 tests: criteria 1–5, enumeration, bounds, throttling, DB facts, configuration, contract subclasses |
| `backend/tests/verification_channel_contract.py` | **new** — the reusable contract suite every adapter must pass |
| `backend/tests/amsdp_test_support.py` | `purge_org` removes the organisation's verification challenges before its patient accounts |
| `backend/tests/test_announcement_delivery_reference_contract.py` | Alembic-head pin → `f4b2d8e6a1c9` |
| `backend/tests/test_schedule_request_contract.py` | Alembic-head pin → `f4b2d8e6a1c9` |
| `docs/implementation/AMSDP_VS-12_Provider_Independent_Contact_Verification_Implementation_Report_V1.0.md` | **new** — this report |
| `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` | §150 (this slice); §151 (publication record) in the follow-up publication commit, as `VS-11` §149 was |
| `docs/governance/AMSDP_Docs_Index_V1.0.md` | `implementation/` row + Revision 201 |

No frontend file changed. No owner-controlled document (§11) was touched. `amsdp` / `amsdp_demo` untouched.
No `.env`, credential or provider secret was read, written or added — the configuration **names** are the ones
Architecture §I.5 already fixes.

## 5. Tests and results (this session, 16 December 2026, `amsdp_test`, `amsdp_test_runner`)

**VS-12 itself**

| Run | Result |
|---|---|
| `tests/test_vs12_verification_adapter.py` | **37 passed** in 23.19 s |
| `tests/test_vs12_verification_adapter.py` + the two Alembic-head contract modules | **92 passed** in 21.56 s |
| `tests/test_schedule_request_contract.py tests/test_announcement_delivery_reference_contract.py` | **55 passed** in 0.64 s (after the head pin moved to `f4b2d8e6a1c9`) |
| `py_compile` on the nine touched Python files | exit 0 |
| OpenAPI (`patient.main.app`) | the three routes are registered: `/api/v1/verification/channel`, `/api/v1/self/verification/challenges`, `/api/v1/self/verification/challenges/confirm` |

**Safety classes (separate processes, as `backend/conftest.py` requires)**

| Selection | Result |
|---|---|
| `-m destructive` | **0 selected** — nothing to run |
| `-m seed` (`AMSDP_TEST_MODE=seed`, `amsdp_test`) | **16 passed**, 1,935 deselected, in 27.19 s |
| `-m "not seed"` (full non-destructive selection) | **95 failed, 1,840 passed, 16 deselected** in 965.56 s |

**Full non-destructive selection — no new failure, exactly 37 new passes**

`pytest -q tests -m "not seed"` on `amsdp_test` as `amsdp_test_runner` returned **95 failed, 1,840 passed,
16 deselected** in 965.56 s (`var/vs12_full.txt`). Compared with the VS-11 run of the identical selection in
this tree (`var/vs11_backend_nondestructive_final.txt`, **95 failed, 1,803 passed, 16 deselected**):

- the two `FAILED` node-id lists compare **equal** — the same 95 pre-existing failures and no others
  (`VS-11-OPEN-03`, root cause still **not** known);
- the pass count rises by **exactly 37** — the VS-12 suite — and by nothing else.

**Regression batch around the files this slice touched**

| Batch | Result |
|---|---|
| `test_vs08_patient_accounts.py test_staff_invitations_and_roles.py test_vs11_platform_console.py` | **54 passed** in 162.16 s |

The two modules that own the surfaces nearest this change — VS-08's patient-account routes (the `patient` app
this slice extends and the `purge_org` helper it changed) and VS-04's invitations (whose delivery stays
`channel_unavailable`) — are unchanged and green.

## 6. Frontend, localisation, mobile

**Not delivered in this slice, and recorded as such (`VS-12-OPEN-01`).** VS-12 §P11 asks for Bangla/English,
mobile-first verification screens with a visible resend and an honest expiry message. No screen was added:

- the verification screens belong to the owner-authored shell (`frontend/components/AppShell.js`, **not** in
  this tree; `GATE-PROTECTED-FE` unpassed), exactly as `VS-11-OPEN-01` records for the admin screens;
- the API a screen would consume is complete and bilingual-ready: `GET /api/v1/verification/channel` gives the
  `configured` flag and reason so the screen can say "no message will be sent" rather than pretend, and the
  refusal codes are the uniform ones a translated `404`/`503` keeps non-disclosing.

What *is* localised today: the `smtp` channel builds its message in the recipient's locale (`bn` / `en`), and
the Bangla body names the code without the code ever reaching a log line.

## 7. Governance and Skill Compliance (`.clinerules` §6)

- **Documents read this session (§12).** `.clinerules`; `docs/governance/AMSDP_Docs_Index_V1.0.md`;
  `docs/plan/AMSDP_Numbered_Vertical_Slice_Task_List_V1.0.md` §6 VS-12 (P1–P13) and VS-13…VS-16;
  `docs/architecture/AMSDP_RBAC_Multi_Tenancy_and_Self_Service_Onboarding_Architecture_V1.3.2.md` §I.3,
  §I.3.1, §I.4, §I.5; `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` (§148–§149);
  `docs/implementation/AMSDP_VS-11_..._Implementation_Report_V1.0.md` (format convention);
  `backend/common/{sms,rate_limit,audit,phone,denial_audit,patient_auth,models}.py`,
  `backend/common/notifications/{providers,config,outbox}.py`, `backend/patient/{main,accounts,self_service}.py`,
  `backend/identity/staff_admin.py`, `backend/tests/{amsdp_test_support,test_vs11_platform_console}.py`.
- **Skills: none installed** (`.clinerules` §5); none claimed. Governance documents were used in the skill slot,
  as §4 requires.
- **Non-negotiables (§3) — how each was met.** No code, destination, secret or DSN password is logged, stored or
  echoed; the code is hashed with a per-challenge salt and compared in constant time; a full contact exists only
  as a mask and a peppered hash; every issue, refusal and verification writes an append-only audit row; the
  schema change is one forward-only idempotent Alembic migration applied to `amsdp_test` only; the tenant key
  stays `organization_id`; no route trusts the request for its channel or its scope.
- **Evidence standard (§7).** `IMPLEMENTED` — the code is in the tree, the router is registered in
  `patient/main.py` and its paths are in OpenAPI. `TESTED` — the named tests pass in this tree (§5).
  **Not `VERIFIED`** — nothing was exercised against the running host stack and no browser ran. **Not
  `ACCEPTED`** — the Product Owner has not signed it.
- **Reuse, not duplication.** The adapter boundary follows the shape of the existing
  `common/notifications/providers.py` (a registered-adapter table and a declared-provider allow-list, never a
  vendor SDK), the throttling reuses `common/rate_limit.hit` and its durable `tracking_rate_buckets`, and the
  audit rows reuse `common.audit.record_audit`. No second rate limiter, audit writer or mobile normaliser was
  written: canonicalisation calls `common.phone.normalize_bd_mobile`.

## 8. Gates, limits and open items

| Gate (Task List §6 VS-12 §P12) | State in this slice |
|---|---|
| `GATE-ARC` | engaged and honoured — Architecture §I.3 (one table, two owner namespaces, the CHECK and the partial unique index), §I.3.1 (preference, availability and selection kept apart), §I.4 (abuse and enumeration controls), §I.5 (configuration names only) |
| `GATE-IMPL` | **passed** — code in the tree, router registered in `patient/main.py`, paths in OpenAPI |
| `GATE-MIG` | engaged and executed **on `amsdp_test` only** (`f4b2d8e6a1c9`); `amsdp` read back unchanged at `d1a4c7e92b38` |
| `GATE-MSG` | **unpassed** — no provider selected. Per §P6 the deliverable stops at the interface, the configuration and the unconfigured path; nothing is sent and no vendor is named |
| `GATE-CRED` | **not engaged** — no credential added, read or changed; `AMSDP_SMTP_*` / `AMSDP_SMS_*` exist as **names** only |
| `GATE-TESTDB` | met for `amsdp_test` (dedicated test database, least-privilege runner, fail-closed mode guard) |
| `GATE-PO-ACCEPT` | **not passed** — this slice awaits review |

**Open items raised here**

- **`VS-12-OPEN-01` — the verification screens are not built.** VS-12 §P11 needs Bangla/English, mobile-first
  screens with a visible resend and an honest expiry message. They need the owner-authored
  `frontend/components/AppShell.js` (`GATE-PROTECTED-FE` unpassed), as `VS-11-OPEN-01` records for the admin
  screens. The API they would consume exists and is tested.
- **`VS-12-OPEN-02` — no SMS adapter, and a patient account has a mobile identifier only.** The SMS provider is
  open (`POB-15`), so the `http_api` channel is a declared slot with no adapter and selecting it is a startup
  error. Because `patient_accounts.identifier_kind` is constrained to `mobile`, a deployment that configures
  only the e-mail relay would answer a patient challenge `503 CHANNEL_NOT_APPLICABLE` — truthfully, but it means
  the MVP e-mail alternative cannot serve *patient* verification until an e-mail identifier exists on
  `patient_accounts`. That is a Product Owner decision with a schema consequence, not something this slice may
  assume.
- **`VS-12-OPEN-03` — the staff/invitation consumer is not wired to the routes.** The state machine serves a
  staff-owned challenge (`test_a_staff_owned_challenge_runs_through_the_same_state_machine` passes) and the
  schema carries `staff_user_id`, but there is no staff-plane route and no `staff_users.email_verified_at` /
  `mobile_verified_at` completion write: Architecture §I.3 names those columns and they do not exist, so adding
  them is its own migration decision. Invitation delivery therefore still answers `channel_unavailable`
  (`VS-03-FU-01` stays open), and an invitation has no owner row to hold a challenge until the invited person
  accepts and becomes a `staff_user`.
- **`VS-12-OPEN-04` — patient login still consults `common/sms.py`, not the new channel layer.**
  `POST /api/v1/self/login` and the self-service enable toggle ask `sms_channel_configured()` (VS-08), which
  returns `False` by design; the verification layer has its own `channel_status()`. Both answers are "not
  configured" today, so behaviour is unchanged, but two predicates for one fact is a drift risk. Unifying them
  changes VS-08's tested surface and is left as its own small change.

**Carried opens, unchanged.** `VS-11-OPEN-01` (admin screens), `VS-11-OPEN-02` (pre-existing
`test_scheduling_front_desk` failure), `VS-11-OPEN-03` (95 pre-existing selection-order-dependent failures —
unresolved, root cause **not** known, carried into the release-readiness assessment), `VS-09-OPEN-01`..`03`,
`VS-07-OPEN-01`/02, `VS-06-OPEN-01`, `VS-04-FU-02`, `VS-03-FU-01`, `M-12`/`Q-C`, `Q-3`, `Q-5`, `D-PICK-1`,
`GATE-PROTECTED-FE`, `GATE-CRED`, `GATE-MSG`.

**Not done.** No deployment; no migration on `amsdp` or `amsdp_demo`; no seed; no credential change; no browser
or live-API verification; no frontend file changed; no message sent through any provider.

## 9. Where this report is written

`docs/implementation/AMSDP_VS-12_Provider_Independent_Contact_Verification_Implementation_Report_V1.0.md`,
under the single authoritative `docs/` tree (`.clinerules` §11), registered in the `implementation/` table of
`docs/governance/AMSDP_Docs_Index_V1.0.md` (Revision 201) and in
`docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` (§150 implementation record in this commit; §151
publication record added in the follow-up publication commit, as `VS-11` §149 was). It is a **new** file: no
collision check found an existing report, and no document was moved, renamed or overwritten, so no
migration-manifest entry is required.






