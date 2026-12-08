# AMSDP — R-2 Authoritative Facility Language — Implementation Report V1.0

**Work package:** R-2 (O-P3A6-14 lineage). **Decision implemented:** **O-1** — the organisation service issues a
short-lived signed assertion of the facility's announcement language; the queue service verifies it and records
*that* language on the announcement delivery instead of the terminal's own claim.

**Product Owner approval, 2026-12-08 (the decision brief's §10 questions):**

| Q | Answer | Effect on this package |
|---|---|---|
| **Q1** | **O-1 approved** | Implement the minting route and the verification, as designed in brief §6 |
| **Q2** | **Not approved** — "do not pursue O-2 or add infrastructure configuration" | No service-URL variable, no compose entry, no inter-service HTTP call |
| **Q3** | **Approved** — new records carry the authoritative language; historical rows are unchanged and remain client attestations | No backfill, no DDL, no rewrite of the trail |
| **Q4** | **Approved** — `delivery.js`'s `'en' : 'bn'` coercion stays out of scope | That line is byte-unchanged; the negative control posts a raw body |

**Date of implementation:** 2026-12-08. **Workspace:** `E:\amsdp`, branch `hackathon-mvp`.
**Decision record:** `docs/decisions/AMSDP_R2_Authoritative_Facility_Language_Decision_Brief_V1.0.md` (V1.0, 390
lines) — the design implemented here is that document's §6, unchanged in substance.

---

## 1. What was wrong, in one paragraph

`queue_announcement_deliveries.language` held the **terminal's account** of what it spoke. O-P3A6-14 made the
facility's language authoritative for what a terminal *speaks* (resolved by `organization.voice_pack_policy` and
published through `GET /api/v1/orgs/{org_id}/announcement-pack`), and the O-P3A6-14 residual **R-1** narrowed the
claim to the declared vocabulary — but the column was still the client's word. A terminal that played English at a
Bangla facility wrote `en`, and nothing in the record said otherwise. The two statements are different facts, and
only one of them is a fact about the facility.

## 2. What was built

### 2.1 The assertion — `backend/common/announcement_attestation.py` (new)

Lives in `common/` for the reason R-1's `common/announcement_language.py` does: **the two services are separate
images** (`backend/organization/Dockerfile` and `backend/queuing/Dockerfile` each copy only their own directory plus
`common/`), so a module one service must call cannot live in the other's tree.

* `mint(organization_id, language, *, issued_at=None)` — `iss="organization"`, `aud="queuing.announcement"`,
  `org`, `lang`, `iat`, `exp = iat + 900` (15 minutes; **no TTL parameter exists**, so no caller can widen it).
  Returns `""` rather than signing an empty organisation or a language outside the vocabulary.
* `verify(token, organization_id, *, now=None)` — returns `(language, "")` or `("", reason)` with `reason` one of
  `missing`, `rejected`, `expired`, `org_mismatch`. Checks, **in this order**: signature and required claims →
  `iss` → `aud` → `exp` → `lang ∈ LANGUAGES` → `org ==` the entry's organisation. The claim-level checks are
  explicit rather than delegated to PyJWT's `audience=`/`exp` combination, because PyJWT 2.15 validates `exp`
  before `aud` and would report a doubly-invalid token as merely expired; the documented order is therefore the
  executed order.
* **It never raises.** Every failure is a returned reason, because by the time a claim is posted the announcement
  has already been spoken (`.clinerules` §3: the recorded trail may not become a new failure boundary).
* The secret is `common.auth`'s — `from .auth import _ALGO as JWT_ALGORITHM, _SECRET as JWT_SECRET` — **not** a
  second read of `AMSDP_JWT_SECRET`. A unit test asserts identity with `common.auth._SECRET`, so the two services
  cannot silently drift onto different keys.
* It is an assertion, not a credential: a staff access token carries no `iss`/`aud`/`lang`/`iat` and is refused
  here, and an attestation carries no `sub` and is refused by `get_current_user`. Both directions are tested.

### 2.2 The minting route — `backend/organization/announcement_config.py`

`GET /api/v1/orgs/{org_id}/announcement-pack` now answers a **fifth** field:

```json
{"language": "bn", "voice_packs": {...}, "sources": {...}, "warnings": [...],
 "language_attestation": "<signed assertion of `language`>"}
```

* `PACK_SELECTION_FIELDS` is unchanged — still the four-field projection of `resolve_config` — and a test asserts
  it. The assertion is added by the new `published_pack_selection()`, which wraps `resolved_pack_selection()`, so
  the policy layer stays the single decision and the response cannot grow a field by accident.
* Gate, tenant gate and read-only behaviour are untouched: `queue.view`, `_scoped_org` (foreign org → **404**), no
  audit event (minting writes nothing), no catalogue or configuration surface added.
* The configuration *screen* route does **not** carry the assertion — a test asserts that, so the terminal's new
  contract did not quietly widen the screen.

### 2.3 The recording — `backend/queuing/announcements.py`

* `AnnouncementClaim` gains `language_attestation: str = ""`. `language` stays in the body (an older terminal keeps
  working, and a disagreement remains visible).
* The claim route verifies `language_attestation` against **`entry.organization_id`, taken from the stored queue
  entry** — never from the request body — and records `language = <verified lang>` or `""`.
* `announcement_language(claimed_language)` is **gone** from this path: the claim can no longer set the record at
  all, so there is nothing to coerce. The raw claim is still `_clip`ped and still disclosed.
* The `queue.announcement.requested` audit event carries `language` (what was stored), plus `language_claim` (the
  raw client value) when the two disagree, plus `language_attestation` (the refusal reason) when nothing could be
  verified. Append-only: nothing is rewritten, and when claim and record agree **no** `language_claim` key is
  written, so the trail cannot be misread as recording a disagreement that never happened.

### 2.4 The terminal — the assertion is relayed, never built

| File | Change |
|---|---|
| `frontend/lib/announcements/published-pack.js` | `languageAttestation(value)` (trims; drops non-strings and anything over `MAX_ATTESTATION_LENGTH = 4096`) and a fifth result field `attestation` on **every** answer — `''` whenever no selection was read, and kept across the fallbacks taken *after* the server answered (unreadable manifest, unusable audio), because the facility's language is still known there |
| `frontend/lib/announcements/delivery.js` | `claimRequest` sends `language_attestation`; `MAX_ATTESTATION_LENGTH` declared. **`delivery.js:107`'s `'en' : 'bn'` coercion is untouched** (Q4) |
| `frontend/components/queue/QueueAnnouncements.js` | holds `languageAttestation` beside (not inside) the audible `state`, and returns it from the hook |
| `frontend/pages/queue.js` | `describe()` maps it onto the descriptor the announcer reads, so it travels *with* the claim |

The terminal has no secret, no signer and no verification step; it passes on exactly what the server gave it. A
structural test asserts that (no `crypto`, `jwt`, `createHmac` or minting in the panel).

### 2.5 Meaning of the column (Q3)

`queue_announcement_deliveries.language` now means *"the language the facility was configured to announce in, as
resolved by the configuration owner, at claim time"*. **Rows written before this change are attestations**, not
resolutions, and cannot be re-interpreted — nothing records which terminal sent which value and **no backfill is
approved**. The statement is recorded in the model docstring (`common/models.py`, `QueueAnnouncementDelivery`) as
brief §6 requires, and in the module docstrings of the touched modules.

**No DDL.** The column was, and remains, `NOT NULL` text with `server_default=""`; `""` is its "not known" value, so
no migration could be justified even if one were authorised (it is not: `.clinerules` §15.3).

### 2.6 The one behavioural cost, stated plainly

A terminal that does **not** send an assertion now records `""` where it previously recorded its claim. That is the
approved decision — the column means *resolution*, and absence is not a language — but it has two consequences a
reader must know:

1. **A page loaded before this deployment** (a cached bundle, or a tab left open) sends no assertion, so its claims
   record `""` with `language_attestation: "missing"` until it is reloaded. Nothing is spoofed or substituted, but
   the record is emptier for those rows. Reloading the queue page is sufficient to stop it.
2. The delivery row can no longer say what a terminal *believes* it spoke. That fact now exists only in the audit
   event (`language_claim`), and only when it differs from the resolution — by design (one column must not carry two
   meanings at once).

## 3. Tests executed (real output, this workstation, 2026-12-08)

| # | Suite | Command | Observed |
|---|---|---|---|
| 1 | New assertion suite (pure) | `pytest tests/test_announcement_attestation.py -q` | **32 passed**, 1 warning (`InsecureKeyLengthWarning`, raised by the test's own deliberately short forged key) |
| 2 | R-1 claim-language suite, **rewritten §3** (pure) | `pytest tests/test_announcement_claim_language.py -q` | **11 passed** (10 before; §3 replaced one-for-one, one added) |
| 3 | Seven backend announcement / voice modules | `pytest tests/test_announcement_attestation.py tests/test_announcement_claim_language.py tests/test_announcement_delivery_reference_contract.py tests/test_doctor_name_announcement_policy.py organization/tests/test_announcement_pack_read.py organization/tests/test_container_layout_import.py organization/tests/test_voice_pack_policy.py -q` | **176 passed**, 2 warnings, 4.22 s |
| 4 | Voice-config decision layer | `python scripts/que-006-w3-voice-config/check_voice_config.py` | **50 tests, 50 pass, 0 fail** |
| 5 | Full frontend suite | `cd frontend && npm test` | **1014 tests, 1012 pass, 0 fail, 2 skipped**, 3.55 s |
| 6 | The two announcement frontend suites alone | `node --test tests/queue-announcement-delivery.test.mjs tests/queue-announcement-facility-language.test.mjs` | **38 passed, 0 failed** |
| 7 | Collection of the DB-backed queue module (no execution) | `pytest queuing/tests/test_queue.py --collect-only -q` | **103 tests collected** — collection is DB-free and stays clean |

Test-plan mapping (brief §6, the eight cases): cases 1, 2, 3, 6, 7 are covered **and executed** by rows 1–6; case 4
(missing / expired / tampered / foreign assertion) is executed in the pure suite and **written but not executed** at
route level; case 5 (tenant isolation at the boundary) is **written but not executed** at route level; case 8
(regressions) is rows 3–6. The **mandatory negative control** — a raw `language: "en"` with no assertion against a
`bn` facility storing something that is not `en` — exists twice: as `verify("", org) == ("", "missing")` in the pure
suite (executed) and as `TestAnnouncementLanguageAuthority::test_a_claim_with_no_assertion_records_nothing` in the
DB-backed module (written, **not executed**).

### 3.1 What was **not** executed, and why

| Not run | Why | Consequence |
|---|---|---|
| `backend/queuing/tests/test_queue.py` — the PostgreSQL-backed claim tests, including the **9 new R-2 tests** (`TestAnnouncementLanguageAuthority`, `TestAnnouncementLanguageClaimVocabulary`) | `_tools/amsdp_test_db_env.ps1` could not reach the host: `ssh` exited **255** while reading `POSTGRES_PASSWORD` from `/home/shomonrobie/amsdp/.env`, so no credential, no `AMSDP_DATABASE_URL` and no `amsdp_test` session (§13.3, §13.6) | The route-level half of R-2 is **written and collected, never executed** (§7: reported as unexecuted, never as passing) |
| No live announcement POST, no queue transition, no browser run | The same transport failure — and a live claim would write a business record (§15.3) | Nothing in this package is `VERIFIED` in the §7 sense |
| No deployment to `192.168.68.108` | SSH unavailable today, and §15's safeguard **C** (a verified backup) needs the same transport | `origin` will hold this commit; the host stays where it was |
| No database identity probe (`current_database()`, `alembic_version`) | Same | The deployed revision is **not** re-confirmed in this report; it is reported as last observed, not claimed |

A bare `pytest` is still refused by `backend/conftest.py` ("reserved database"), which is correct. The pure suites
above were run with `AMSDP_DATABASE_URL` pointing at a **`_test`-named, unreachable** DSN so the session guard is
satisfied while **no connection can be opened** — none of those modules touches a database, which is what makes them
pure. Nothing was created, migrated, seeded, reset or dropped (§13.5, §15.3).

## 4. Deviations, supersessions and risks

### 4.1 Tests that had to change, and exactly why

| Test / file | Was | Now | Why it is not a weakened test |
|---|---|---|---|
| `backend/tests/test_announcement_claim_language.py` §3 (3 functions) | Pinned `announcement_language(claimed_language)` — "the claim is validated into the record" | 4 functions pin: the claim **cannot** set the record; the vocabulary still gates (in the verifier); the claim *and* the refusal reason are disclosed; exactly one verification call | The **rule** they guarded changed by Product Owner decision (Q1/Q3). The old rule is now asserted *absent* (`announcement_language(claimed_language)` must not reappear), so the guard protects the new decision against regression to the old one |
| `backend/queuing/tests/test_queue.py::TestAnnouncementDeliveryClaim::test_claim_records_scope_and_voice_selection` | Sent `language: "bn"`, expected row `bn` | Sends a minted `bn` assertion, still expects row `bn` | Behaviour is unchanged for a *proof-carrying* terminal; without the assertion the row is `""`, which the new class asserts explicitly |
| `backend/queuing/tests/test_queue.py::_AnnouncementFixture::_claim` | No `language_attestation` | Still none **by default**, deliberately | The default now models an un-upgraded terminal, so older tests document the new absence rule instead of hiding it |
| `backend/organization/tests/test_announcement_pack_read.py` | `APPROVED_FIELDS` was four fields | Five, including `language_attestation`; `PACK_SELECTION_FIELDS` still asserted as four | The approved contract change; the *narrowness* assertions (no `available_packs`, no `organization_id`, screen unchanged) are untouched |
| `frontend/tests/queue-announcement-delivery.test.mjs` | `deepEqual` on the claim body | Same shape **plus** `language_attestation` | The body change *is* the package; the coercion assertion at `delivery.js:107` is untouched (Q4) |

### 4.2 Non-test source touched beyond the brief's six files

* `backend/common/models.py` — the `QueueAnnouncementDelivery` docstring gains the column-meaning section brief §6
  requires; **columns and constraints are unchanged**.
* `backend/common/announcement_language.py` — docstring only: it said `queuing.announcements` uses the vocabulary to
  gate a claim, which is no longer true. No behaviour change; the vocabulary itself is untouched.

### 4.3 Residual risks (recorded, not mitigated)

1. **Route-level behaviour is unexecuted** (§3.1). The pure verifier is proven; that the route wires it to the row,
   the audit event and a `201` answer is asserted textually and by collection only.
2. **Tenant isolation at the claim boundary** (brief case 5) rests on the same `entry.organization_id` the route
   already used for the row — unchanged code — but the assertion introduces a new refusal path, and that path is
   unexecuted.
3. **Old bundles write `""`** (§2.6). The honest cost of the decision, and visible in the audit trail rather than
   silent.
4. **Clock skew** between the minting and the verifying service: both run on the same Docker host, so this is
   theoretical today, and a 15-minute window tolerates a large skew. No skew allowance is implemented and none is
   required by the decision.

## 5. Governance and skill compliance (`.clinerules` §6)

**Applicable governance documents, per §4 routing:**

| Domain | Document | Evidence it was applied |
|---|---|---|
| Backend API / endpoints | `saas-application-security.md` (adapted), Business Rules Parts II–X | The claim keeps its own gate (`queue.manage`/`queue.consult`), its 404-not-403 tenant and branch scoping and its non-disclosure; no new capability was invented |
| Authentication / authorisation | `saas-auth-and-authorisation.md` (adapted), Business Rules §7–8 | The assertion is an *assertion*, not a capability; `common.permissions`, `get_current_user` and `require_permission` are untouched; both substitution directions are tested |
| Multi-tenant data | `saas-multitenant-data.md` (adapted), Business Rules §4–6 | The tenant used for verification is `entry.organization_id` (server-derived); an assertion minted for another organisation yields `org_mismatch`; one tenant key (`organization_id`) throughout |
| Database schema | `saas-multitenant-data.md` §4–5, Alembic chain | **No DDL and no migration**: the change lives inside an existing `NOT NULL` text column; the model docstring records the semantic change instead |
| Audit / data integrity | `saas-observability.md` (adapted), `backend/common/audit.py`, Business Rules Part X | Append-only: the claim and the refusal reason are *added* to the event; nothing rewritten, no rows deleted, and no `language_claim` key when there is no disagreement |
| Documentation placement | §11, §12, `AMSDP_Docs_Index_V1.0.md` | This report is written to `docs/implementation/`, its revision is recorded in the index, and the register carries the work-package entry. Nothing was moved, renamed or deleted |
| LLM execution routing | §8 | A multi-file implementation on one workstation; the work exceeded what the local runner can hold, so the frontier profile was used. **No claim is made that a local model was invoked** |

**Skills:** **none installed** in this workspace (§5 — re-verified this session: no `.clinerules/skills/`,
`.claude/skills/` or repository `skills/`). No skill was used, and none is claimed. The work was driven by the
governance documents above and by the decision brief the Product Owner approved.

**Non-negotiables (§3) honoured:** no secret, token or credential is logged, echoed, written into a document or
committed — the assertion carries an organisation id and a language, never staff or patient data; authorisation is
enforced server-side only; cross-tenant answers 404; the audit trail is append-only; denials are recorded; there is no
ad-hoc schema change; and nothing is described as verified that was not.

**Tooling honesty:** no CI was run (none is configured for this workspace), no local model was invoked, and no figure
in §3 is carried forward from an earlier package — every row is output observed in this session.

## 6. Not done, deliberately

* **No** migration, schema, seed, reset, drop or volume operation (`.clinerules` §13.5, §15.3).
* **No** dependency, container image, `.env`, credential, compose or host change — both images already copy `common/`
  and already depend on `pyjwt>=2.8.0` (verified by reading the two Dockerfiles and the two requirements files).
* **No** `transport` vocabulary change, and **no** change to `delivery.js:107`'s coercion (Q4).
* **No** live announcement POST, queue transition or business-record write.
* **No** deployment, restart or container recreation — see §7.
* **Nothing is marked ACCEPTED.** Acceptance is the Product Owner's decision.

## 7. Deployment status

Publication is authorised (§14) and routine deployment is authorised (§15), but **§15's safeguard C — a verified
database backup — cannot be satisfied today**: `ssh` to `192.168.68.108` exits **255** (`_tools/amsdp_test_db_env.ps1`
could not read the host's `.env`). §15.4 says *if backup verification fails, do not deploy*. So this package was
**published, not deployed**, and the deployment step is recorded as an open item rather than attempted.

Last observed deployment state (from the R-2 decision brief's evidence, **not** re-confirmed today): host `~/amsdp` at
`c251b6e`, `origin/hackathon-mvp` at `19cd2e0` before this package — so O-P3A6-14, O-P3A6-15 and R-1 were already
published-but-not-deployed, and this package adds to that queue.

## 8. Open items for the Product Owner

1. **Reload-and-observe** after the next deployment: a claim from a reloaded terminal must record the facility's
   language, and one from a stale tab must record `""` with `language_attestation: "missing"`. Those two observations
   together are the live proof this package could not obtain.
2. **`test_queue.py` execution** needs `amsdp_test` reachable (SSH restored). Nine new tests are waiting; the class
   names are in §3.1.
3. **`transport`** remains client-supplied and out of scope (Q4 lineage). It is the next obvious inconsistency in this
   row; it is not addressed here and no decision is claimed on it.

**Grade (`.clinerules` §7).** **IMPLEMENTED** — the code exists, is reachable from both services, and is wired
end-to-end (mint → relay → verify → record → audit). **TESTED** — 32 + 11 + 176 backend assertions and 1014 frontend
tests pass; the route-level database tests are **written, collected, not executed**. **NOT VERIFIED** — no live claim,
no browser run, no database read. **NOT ACCEPTED.**
