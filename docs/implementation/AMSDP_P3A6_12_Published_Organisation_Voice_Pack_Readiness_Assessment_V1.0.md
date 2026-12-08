# AMSDP O-P3A6-12 — Published Organisation Voice-Pack Readiness and Verification Plan V1.0

**Date:** 2026-12-08
**Authority:** the O-P3A6-12 task instruction, read with `.clinerules` §7 (evidence standard), §9 (execution
boundaries), §11 (documentation output), §12 (reading and retrieval), §13 (development environment and database
access) and §15 (what deployment authority does **not** cover).
**Scope:** a *development-readiness investigation*. This document plans and assesses; it does not implement, deploy
or publish anything.
**Companions:** `docs/implementation/AMSDP_P3A6_10_Queue_Announcement_Evidence_Addendum_V1.0.md` (O-P3A6-10
evidence and proposed closure); register §§107–108; Docs Index Revision 154.

---

## 1. The question, and the vocabulary used to answer it

O-P3A6-12 was raised in register §106 because the published-pack path could not be exercised:

> The **published-pack** path could not be exercised because the host holds no pack and creating one is a business
> write (**O-P3A6-12**).

The readiness question is therefore concrete: **can an organisation own, publish and *hear* its own voice pack,
with the delivery recorded truthfully — and if not yet, exactly what stands in the way?** Every finding below is
graded in one of six terms, and the terms are not interchangeable:

| Grade | Meaning in this document |
|---|---|
| **IMPLEMENTED** | code exists and is reachable; cited by file and line |
| **TESTED** | a named suite that exercises the claim passed **in this tree, during this task** |
| **VERIFIED** | a second, independent artefact confirms it (live read, container inspection, executed command) |
| **NOT VERIFIED** | no independent artefact exists, though the code may be correct |
| **BLOCKED** | cannot be established in this environment, with the reason named |
| **REQUIRES PO DECISION** | a business/product choice that is not mine to take |

A green suite never promotes a claim to VERIFIED; a document never proves implementation.

---

## 2. Method, and the evidence this document rests on

**Source inspection (read in full or in the cited ranges).**
`backend/organization/voice_packs.py` (657 lines), `backend/organization/voice_pack_policy.py` (953 lines),
`backend/organization/announcement_config.py` (601 lines), `backend/queuing/announcements.py` (335 lines),
`backend/queuing/announcement_policy.py` (72 lines), `backend/common/models.py` (`AuditEvent`, `staff_users`),
`backend/conftest.py` (361 lines), `backend/common/test_safety.py`,
`frontend/lib/announcements/published-pack.js` (374 lines), `voice-packs.js` (146), `segments.js` (241),
`frontend/pages/voice-packs.js` (592), `frontend/lib/voice-pack-admin.js` (364),
`frontend/components/queue/QueueAnnouncements.js` (357), `frontend/pages/login.js`, `frontend/next.config.js`,
`frontend/Dockerfile`, `backend/organization/Dockerfile`, `docker-compose.yml` (organization service block),
`frontend/public/audio/manifest.json`.

**Commands executed during this task** (no business write, no deployment, no migration):

| Command | Result |
|---|---|
| `pytest organization/tests/test_voice_pack_policy.py test_announcement_pack_read.py test_container_layout_import.py` | **69 passed** (50 policy + 18 narrow-route + 1 container layout), 2.36 s |
| `node --test tests/voice-pack-admin.test.mjs tests/voice-pack-audition.test.mjs tests/voice-pack-versions.test.mjs tests/queue-announcement-published-pack.test.mjs tests/queue-announcement-pack-read.test.mjs tests/queue-announcement-voice-packs.test.mjs` | **98 tests / 98 pass / 0 fail / 0 skipped** |
| `python scripts/que-006-w3-voice-config/check_voice_config.py` | **50 tests, 50 pass, 0 fail** (the dependency-free policy runner) |
| `git rev-parse HEAD`, `git ls-remote`, `git status --porcelain` (workstation) | HEAD `203d368…`; 14 working-tree entries (5 modified, 9 untracked), all pre-existing owner work |

**Read-only host inspection** (`ssh shomonrobie@192.168.68.108`, `docker compose exec`, `psql` SELECTs only):
delivery rows, queue entry status/history, `audit_events` tail, table counts, `alembic_version`, container
`/var` listing, `git rev-parse`/`for-each-ref`/`status -sb` in `~/amsdp`. No fetch, no reset, no reconcile, no
write.

**A safety note that matters for reproducibility.** The tool session's `AMSDP_DATABASE_URL` is
`postgresql+psycopg2://amsdp@127.0.0.1:1/amsdp_unit_p3a6` — **unreachable and non-reserved**. `common/test_safety`
resolves it, `backend/conftest.py` therefore permits non-destructive sessions and refuses the reserved names
(`amsdp`, `amsdp_demo`, `postgres`, `template*`) outright. The consequence is deliberate: no database-backed suite
can reach the development database by accident from here, and every DB-backed module remains **unexecuted**,
which this document reports as such (never as passing, never as skipped).

---

## 3. The architecture as it actually exists

### 3.1 The registry is the database, not the filesystem

One table, `voice_packs`, one row **per version** (`voice_packs.py:64–111`). The primary key is the version's own
identifier (`platform-en-female-1`), which is also the asset directory name and the `packId` the installer
receives. `voice_name` groups a persona so the next version number can never be reused. The uniqueness rule is
`(organization_id, language, voice_name, version)`; `organization_id` NULL means a **platform** pack. There is no
second tenant column.

Assets live under `PACK_ROOT` (`voice_packs.py:59–61`), default `backend/var/voice-packs`, one directory per pack
id, and are served **only** through an authenticated route (`GET /api/v1/voice-packs/{id}/assets/{path}`,
`voice_packs.py:466–499`) that re-validates the path and requires the file to be declared in the pack's manifest.
No filesystem path is ever returned to a client and no organisation pack is a public URL.

### 3.2 The lifecycle, and who may drive it

`voice_pack_policy.py:114–149` defines the transitions and the roles; `voice_packs.py:608–615` names the audit
action for each step.

| Step | From → To | Roles | Capability | Audit action |
|---|---|---|---|---|
| `validate` | `draft`/`rejected`/`validating` → `pending_review` (or `rejected`) | `super_admin`, `org_admin` | `org.manage` | `voice_pack.validated` |
| `submit` | `draft`/`rejected` → `pending_review` (requires `validation_status = pass`) | `super_admin`, `org_admin` | `org.manage` | `voice_pack.submitted` |
| `approve` | `pending_review` → `approved` (named reviewer + time mandatory) | `super_admin` | `platform.admin` | `voice_pack.approved` |
| `reject` | `pending_review` → `rejected` | `super_admin` | `platform.admin` | `voice_pack.rejected` |
| `publish` | `approved` → `published` (requires pass + recorded approval) | `super_admin` | `platform.admin` | `voice_pack.published` |
| `retire` | `published`/`approved`/`pending_review`/`rejected` → `retired` (row kept) | `super_admin` | `platform.admin` | `voice_pack.retired` |
| `availability` | published **platform** pack released / withheld | `super_admin` | `platform.admin` | `voice_pack.availability_changed` |

Only `published` is selectable (`SELECTABLE_STATUS`, `voice_pack_policy.py:102`). **An organisation can create,
validate and submit its own pack; it can never approve, publish, retire or release one.** That is deliberate —
assignment §3.5 forbids marking a pack human-approved without a human review, and `transition()` refuses
`approve`/`publish` unless a reviewer identity and review time are supplied (`voice_pack_policy.py:507–533`).
It does, however, define the product workflow: **an organisation-owned pack is always published by the platform
administrator** (see D-5 in §5 and the decision list in §13).

### 3.3 Configuration and resolution — one precedence rule, server-side

Two recorded settings, deliberately separate: a platform default row (`announcement_platform_config`, one row,
id `platform`) and a per-organisation block in `organizations.config["announcement"]`
(`announcement_config.py:69–86, 110–130`). Language and voice are independent settings, per language.

`voice_pack_policy.resolve_config` (`:321–382`) is the **single** precedence implementation: organisation pack for
that language → platform default for that language → nothing (`no_voice_pack`). Never a different language, never a
different persona, never browser speech (`ALLOW_SYNTHESIS_FALLBACK = False`, `:154`). Every step down appends a
warning naming the language, the source and the reason, so a client can say what is in force and why a configured
pack was refused.

Three reads exist, and the difference between them is the point:

| Route | Capability | Answers |
|---|---|---|
| `GET /api/v1/platform/announcement-config` | `platform.admin` | platform defaults, resolved, + the platform packs it may name |
| `GET /api/v1/orgs/{id}/announcement-config` | `org.read` | the configuration **screen**: override, platform, `resolved`, `available_packs` |
| `GET /api/v1/orgs/{id}/announcement-pack` | **`queue.view`** | **only** `language`, `voice_packs`, `sources`, `warnings` |

The third is O-P3A6-1's fix and is what a queue terminal reads (`announcement_config.py:396–464`). The projection
is server-side (`resolved_pack_selection`, `:406–426`) and a test asserts the field set — the interface is not the
boundary.

### 3.4 The terminal

`QueueAnnouncements.js:117–209` builds the built-in descriptor from `/audio/manifest.json`, then (only if a tenant
and a built-in catalogue exist) calls `loadPublishedPack`. `published-pack.js` resolves, fetches the manifest,
fetches **every** declared clip with the caller's bearer token and hands them to the existing player as `blob:`
object URLs keyed by the exact `src` the player computes (`:236–245`). Every refusal returns the built-in
descriptor **and a reason**; the reason is exposed as `data-pack-reason` / `data-pack-source` for diagnosis and is
never rendered as an error.

**One defect lives here and it is the one that made O-P3A6-10's announcement English:** the terminal's language
comes from the operator's **interface locale**, not from the server's resolved `language`
(`QueueAnnouncements.js:88–91` — "The facility language setting (OD-2) does not exist yet"). The narrow route
returns `language` and the terminal ignores it. See D-2.

### 3.5 Claim, delivery and outcome — one row per call event

The announcement is *not* a queue mutation, so no new capability was invented: the claim is gated on `queue.manage`
or `queue.consult` (`announcements.py:69–71, 115–119`), and tenant/branch scope are the queue service's own rules
(foreign or out-of-branch ⇒ **404**). One row per call event is enforced in the database, not in JavaScript:
`call_event_id` is `UNIQUE` and the insert is `INSERT … ON CONFLICT (call_event_id) DO NOTHING RETURNING id`
(`:92–103`). The winner is told `201`; every other terminal gets `200` with `claimed: false` and may report
`skipped_duplicate` for the audit. A delivery starts `requested` and settles into exactly one outcome; a settled
row is never rewritten (`409`), and a repeated identical report is idempotent and writes no second audit row.

### 3.6 Audit and tenant isolation

Pack events are audited into the trail that matches their scope — a tenant pack into `audit_events` with
`organization_id`, a platform pack into `platform_audit_events` (`voice_packs.py:191–210`) — with
`target_id = "<pack id>@<version>"`. Configuration changes are audited on both scopes
(`announcement_config.platform_updated`, `announcement_config.updated`, `announcement_config.rolled_back`).
Announcement *use* is audited as `queue.announcement.requested` / `.completed` with the language, pack id, version
and transport in the `after` payload.

Tenant isolation is enforced in four independent places: `_visible` / `_visible_or_404` (`voice_packs.py:171–188`),
`_may_stream` (`:310–323`), the `_selection_pack_rows` exclusion of foreign packs (`announcement_config.py:321–340`,
so a foreign pack is `pack_not_found`, never `pack_foreign_organization`), and `_scoped_org` on every org route.
Cross-tenant answers are **404**, never 403.

---

## 4. The end-to-end sequence a published organisation pack requires

Each step is marked with its readiness today. This is the checklist the next test must satisfy, in this order.

| # | Step | Route / artefact | Readiness |
|---|---|---|---|
| 1 | **Create an organisation-owned pack** (metadata + manifest + audio, base64 JSON) | `POST /api/v1/voice-packs` (`org.manage`; scope from the token) | **IMPLEMENTED**, **TESTED** (18 DB-free route tests cover the refusals; the DB-backed lifecycle suite is **unexecuted**), **NOT VERIFIED** live. **No UI calls it** — D-3 |
| 2 | **Associate the required audio assets** | same call, `files[]` | **IMPLEMENTED**; validation sniffs the real container, checks both checksums, refuses orphans/duplicates/missing required assets (`voice_pack_policy.py:795–924`) |
| 3 | **Validate completeness and compatibility** | `POST /{id}/validate` (re-reads the stored manifest **and** the files on disk, `_file_problems`) | **IMPLEMENTED**, **TESTED**; but "complete" means only *structurally* valid — D-6 |
| 4 | **Submit for review, be approved, be published** | `POST /{id}/submit` → `/approve` → `/publish` | **IMPLEMENTED**; approve/publish require `super_admin` — D-5 (**REQUIRES PO DECISION** on whether that is the intended product flow) |
| 5 | **Resolve the published pack for that organisation and language** | `PUT /api/v1/orgs/{id}/announcement-config` then `GET …/announcement-pack` | **IMPLEMENTED**, **TESTED** (18 narrow-route tests, 50 policy tests), **NOT VERIFIED** live |
| 6 | **Announce using the published pack** | `/queue` panel → `loadPublishedPack` → player | **IMPLEMENTED**; **blocked by D-2** for any facility whose UI locale differs from its configured language, and by D-1 across a redeploy |
| 7 | **Persist the delivery and outcome** | `POST …/announcement`, `POST …/announcements/{id}/outcome` | **IMPLEMENTED**, **VERIFIED** live (O-P3A6-10, with the *built-in* pack) |
| 8 | **Prove another organisation cannot reach or use that pack** | 404 on list/manifest/asset/config-selection | **IMPLEMENTED**, **TESTED** without a database; the SQL-level isolation is **NOT VERIFIED** (DB-backed suite unexecuted) |

**Readiness verdict: the workflow is complete in code, but it is not yet exercisable end-to-end as a product.**
Three things stand between "implemented" and "verified end-to-end": pack assets are not persisted across a
container recreation (**D-1**), the terminal may speak a different language from the one configured (**D-2**), and
there is no operator path to create a pack at all (**D-3**).

---

## 5. Defect and gap register

Severity is about *consequence to the final product*, not about effort. "Evidence" is what was actually inspected.

| ID | Severity | Finding | Evidence | Grade |
|---|---|---|---|---|
| **D-1** | **Critical** | **Uploaded pack audio is stored inside the container's writable layer and is destroyed by any recreate/rebuild.** `PACK_ROOT` defaults to `…/var/voice-packs` beside the module — in the image that resolves to **`/var/voice-packs`** — and the `organization` service in `docker-compose.yml` declares **no volume** and no `AMSDP_VOICE_PACK_ROOT`. A routine deployment (§15) recreates the container; the `voice_packs` rows survive in PostgreSQL and the audio does not, so every published pack afterwards answers `404 asset not found`, the terminal falls back to the built-in catalogue, and the facility silently loses the voice it published. | `voice_packs.py:59–61`; `backend/organization/Dockerfile` (no `VOLUME`, no `USER`, `WORKDIR /app`); `docker-compose.yml` `organization:` block (build/ports/environment/depends_on/healthcheck only); live check `docker compose exec organization ls -ld /var/voice-packs` → **No such file or directory** (nothing uploaded yet, so no data has been lost *so far*) | **VERIFIED** (configuration and container inspected) |
| **D-2** | **High** | **The terminal speaks the operator's UI locale, not the facility's configured announcement language.** The narrow route returns the server-resolved `language`, and `QueueAnnouncements.js` ignores it (`const language = getLocale() === 'en' ? 'en' : 'bn'`). Consequences: a Bangla-configured facility with an English-UI browser speaks English (exactly what O-P3A6-10 heard — the delivery recorded `language=en` while the route answered `bn`); a facility that published only a Bangla pack is never heard on an English-UI terminal, because `voice_packs.en` resolves to null and the built-in English catalogue wins. | `QueueAnnouncements.js:88–91, 171–179`; `published-pack.js:264–272, 304–305`; O-P3A6-10 delivery row vs Revision 153's `language='bn'` | **VERIFIED** (code + live delivery row) |
| **D-3** | **High** | **There is no operator path to create or upload a voice pack.** `/voice-packs` offers list, audition, lifecycle actions, version history, configuration and rollback — and **no create/upload form**. `POST /api/v1/voice-packs` has **no caller anywhere in `frontend/`**; creating an organisation pack today requires `curl` with base64 audio. A "final product" claim cannot survive that. | `frontend/pages/voice-packs.js` (only `GET`, `POST /{id}/{action}`, `PUT config`, `POST rollback`); `git grep` for `api/v1/voice-packs` across `frontend/` | **VERIFIED** |
| **D-4** | Medium | **"Completeness" is not validated against what an announcement needs.** `validate_manifest` checks structure, uniqueness, declared roles and upload/checksum integrity, but nothing asserts the pack contains the clips an announcement actually resolves: prefix, ten digits, and either the room triple or the no-room phrase. A pack with one valid asset can validate, be approved, be published and be selected — and then fail at the terminal (`missing_asset`) on every announcement. | `voice_pack_policy.py:744–786` (no coverage rule) vs `frontend/lib/announcements/segments.js:61–74, 198–212` (the required set is client-side only) | **VERIFIED** (code) |
| **D-5** | Medium · **REQUIRES PO DECISION** | **An organisation cannot publish (or retire) its own pack.** `approve`/`reject`/`publish`/`retire` are `super_admin` only. Correct against assignment §3.5 (no self-approval), but it makes the product workflow *two-party*: the facility submits, the platform reviews and publishes. The screen already renders that refusal honestly ("platform only"). The decision needed is whether a two-party flow is the intended product, or whether a delegated reviewer role is required for a facility to go live without platform staff. | `voice_pack_policy.py:139–149`; `voice-pack-admin.js:41–84`; `voice_packs.py:699–735` | IMPLEMENTED as designed; **decision open** |
| **D-6** | Medium | **A valid pack can be unplayable because the terminal caps the prefetch.** The server accepts up to **250** assets (`MAX_PACK_ASSETS`); the terminal refuses more than **60** clips (`MAX_PACK_CLIPS`), reports `pack_too_large` and falls back to the built-in catalogue. Nothing reconciles the two numbers and nothing warns the publisher. (The concrete form of the earlier O-P3A6-3 note.) | `voice_pack_policy.py:614`; `published-pack.js:64–65, 204–206` | **VERIFIED** (code) |
| **D-7** | Medium | **The delivery row records what the client claims, not what the server resolved.** `voice_pack_id` / `voice_pack_version` arrive in the claim body and are stored after trimming (`_clip(…, 80)`, `max(0, int(…))`) with no comparison against `resolve_config`, so a terminal — or a script — can write an arbitrary pack id into the delivery record. Nothing is *authorised* by that value, so this is an evidence-quality gap, not an access-control one. Minimal correction: stamp the resolved selection server-side, or refuse a claim whose pack is not the one resolved for that tenant and language. | `announcements.py:139–145, 284–286`; O-P3A6-10 delivery row | **VERIFIED** (code + row) |
| **D-8** | Low | **A draft's content cannot be corrected.** No route updates a version's manifest or files, and `policy.assert_mutable` is referenced by tests but by **no router**. A rejected v1 is repaired by uploading a **v2** — acceptable, but undocumented for operators, and it leaves dead code behind. | `voice_packs.py` (no update route); `assert_mutable` appears only in `test_voice_pack_policy.py:402–405` | **VERIFIED** (code) |
| **D-9** | Low | **Assets are written before the database row is committed.** If the commit fails, the files stay on disk with no row referencing them. Harmless today (empty `voice_packs`, one directory per id), but it will accumulate after real uploads. | `voice_packs.py:556–584` | **VERIFIED** (code) |
| **D-10** | Low | **A client-supplied `version` is accepted if unused.** `version = data.version or next_version(...)` refuses only a *duplicate* number, so a caller may create v5 over an empty v2–v4 and the history shows gaps. Cosmetic, no exposure. | `voice_packs.py:544–552` | **VERIFIED** (code) |
| **D-11** | Low | **Documentation drift in the client.** `frontend/lib/announcements/voice-packs.js:18–20` still states "The server half of W3 … is **NOT** implemented". The server half has existed since W3 and is deployed; a reader trusting that comment would conclude the opposite of the truth. | file header, lines 18–21 | **VERIFIED** |
| **D-12** | Low | **A terminal's fallback is invisible to the server.** When the published pack cannot be read or fetched the terminal falls back with a reason visible only in local `data-` attributes; no server-side event or metric records it, so support learns about a broken pack from a user rather than from the system. | `QueueAnnouncements.js:199–206`; `published-pack.js` (no reporting path) | **VERIFIED** (code) |

**Not defects, recorded so they are not "fixed" by mistake.** Browser speech synthesis is deliberately
unavailable (`ALLOW_SYNTHESIS_FALLBACK = False`); the built-in catalogue is deliberately the fallback of last
resort; organisation packs are deliberately never public URLs; a published version is deliberately immutable; and
`available_to_organizations` deliberately exists only for **platform** packs (an organisation's own pack is always
available to it — `voice_packs.py:738–764`).

---

## 6. Test coverage, and where it is missing

### 6.1 What exists and what was executed in this task

| Suite | Covers | Executed here |
|---|---|---|
| `backend/organization/tests/test_voice_pack_policy.py` (50) | role matrix, precedence, lifecycle refusals, immutability, metadata, upload validation, path traversal, container sniffing, descriptor contract | **50 passed** |
| `backend/organization/tests/test_announcement_pack_read.py` (18) | the narrow route: capability gate, tenant gate, four-field projection, fallback reasons | **18 passed** |
| `backend/organization/tests/test_container_layout_import.py` (1) | the *image* layout imports and mounts the W3 routers (the defect class that only appears in a container) | **1 passed** |
| `frontend/tests/voice-pack-admin.test.mjs`, `voice-pack-audition`, `voice-pack-versions` | the screen's rules mirror the policy; audition paths; version history | part of **98 passed** |
| `frontend/tests/queue-announcement-published-pack`, `-pack-read`, `-voice-packs` | the seven-step fallback ladder, the narrow path, reason contract, selection precedence | part of **98 passed** |
| `scripts/que-006-w3-voice-config/check_voice_config.py` (50) | dependency-free re-execution of the policy suite on a host without pytest | **50/50** |
| `backend/organization/tests/test_voice_packs_api.py` (≈24 test methods) | the **database-backed** lifecycle: denied-API matrix, isolation, inheritance, rollback, upload refusals, "nothing becomes active without validation, review and publication" | **UNEXECUTED** — needs a PostgreSQL stack and `purge_org`; no approved dedicated test database (§13.5). Reported as unexecuted, never as passing. |
| `backend/organization/tests/test_announcement_pack_read.py` note in its header | explicitly *not* covered: that SQL visibility (unreleased platform pack, foreign tenant pack) is enforced by the query itself | **NOT VERIFIED** |

### 6.2 Missing coverage — the tests that would have caught D-1…D-7

1. **No test asserts pack assets survive a container recreation.** This is infrastructure, so no unit test can see
   it; the gap is real but the check is a compose-file assertion (`organization` must mount a volume whenever
   `AMSDP_VOICE_PACK_ROOT` is set) plus a smoke test in the deployment runbook.
2. **No test asserts the terminal speaks the language the server resolved** — because it does not (D-2). A test
   asserting `loadPublishedPack({language: serverLanguage})` would pass today; the missing assertion is at the
   panel's seam: the `language` passed to the loader must come from the narrow read, not from `getLocale()`.
3. **No test asserts a pack can be created without `curl`** (D-3) — a UI test that starts from the library screen
   and ends with a draft pack would fail immediately today.
4. **No test asserts a published pack declares the clips an announcement needs** (D-4). The natural home is
   `voice_pack_policy.validate_manifest`, with the required role set mirrored from `segments.js` — the two halves
   are already kept in step by a vocabulary test for the *warning codes*, and the same discipline is missing for
   the *required phrases*.
5. **No test reconciles `MAX_PACK_ASSETS` (250) with `MAX_PACK_CLIPS` (60)** (D-6).
6. **No test asserts the claim's pack identity matches the server's resolved selection** (D-7).
7. **No end-to-end test exercises upload → validate → submit → approve → publish → configure → announce → delivery
   with a real database.** The pieces are individually covered; the seam between "published" and "heard" is not,
   and that seam is exactly O-P3A6-12.

---

## 7. English and Bengali readiness

**The required clip set is defined in the client, per language** (`segments.js:61–74`): a prefix phrase, the ten
digits, and then either `roomPrefix + digits + roomSuffix` (with a room) or `noRoom`. Asset ids are
language-prefixed (`en.phrase.room-suffix`, `bn.phrase.room-locative`), so a pack's ids are language-specific even
though the ids themselves are language-neutral ASCII.

| Language | Required ids | Built-in catalogue | Status |
|---|---|---|---|
| `en` | `en.phrase.token-number`, `en.digit.0–9`, `en.phrase.proceed-to-room`, `en.phrase.room-suffix`, `en.phrase.no-room` (14) | **14/14 present**; durations 0.30–1.72 s (genuinely varied) | **COMPLETE**; audibility attested once (O-P3A6-10) |
| `bn` | `bn.phrase.token-number`, `bn.digit.0–9`, `bn.phrase.room-prefix`, `bn.phrase.room-locative`, `bn.phrase.no-room` (14) | **14/14 present**; every duration is **1.82 s** except `no-room` (2.45 s) | **COMPLETE in structure**, audibility **NOT VERIFIED** |

**One pack cannot serve both languages.** `language` is a column on the pack, `check_selectable` refuses a
language mismatch, and `validate_asset` refuses an asset whose `language` differs from the pack's. Therefore the
final product needs **one published pack per language** (or one per language per persona), plus **two independent
selections** (`voice_packs.en`, `voice_packs.bn`) — which the configuration model already provides. The uniform
1.82 s durations in the Bangla catalogue are recorded as an observation only: they are consistent with
standardised/generated clips rather than varied recordings, and no listening test has ever been performed
on them. **No claim of Bengali audibility is made anywhere in this document.**

**Missing or invalid audio is handled safely, in two different layers:** at publish time a required asset whose
bytes are absent from disk fails validation (`_file_problems`, `voice_packs.py:618–637`); at announce time a clip
missing from the manifest fails the announcement (`missing_asset`) rather than substituting a different phrase or
a different language. What is **not** handled is the *schema-level* completeness check (D-4) — nothing at
publication time knows which phrases an announcement needs.

---

## 8. Static-export login investigation — root cause and minimal correction

### 8.1 Correcting one premise first

The earlier record called the deployed frontend a "static export". It is not. `frontend/Dockerfile` runs
`npm run build` and then `npm start`, the deployed container contains `.next` and **no `out/`**, and
`next.config.js` sets no `output: 'export'` — so the deployment is a **Next.js 14 production server**. That
correction matters because it removes a whole class of suspected causes (no static-host rewrite loss, no
`trailingSlash` behaviour) and leaves a smaller, exact one.

`/login` is nonetheless **pre-rendered at build time** (the page has no server-side data fetch), served as HTML,
and made interactive when React hydrates. `/` is the public website (owner's uncommitted work); `/login` and `/`
are distinct pages, and the rewrites that proxy `/api/v1/...` to the services are declared in `next.config.js` and
apply on the server, not in the static HTML.

### 8.2 The actual root cause

`frontend/pages/login.js` renders a **native `<form onSubmit={h}>`** whose submit button is `type="submit"`, and
whose inputs are `required`. Nothing else attaches login logic. Therefore:

1. **Before hydration**, the submit handler does not exist. Clicking the button performs the browser's **native
   form submission**: the form has no `action` and no `method`, so the default is `GET` to the *current URL* with
   the field values appended as a query string. The page reloads, appears to "do nothing", and — because the
   submission never reaches `/api/v1/staff/login` — **no login attempt is recorded anywhere**. That is precisely
   the observation: no `login_attempts` row, no API call, a reload.
2. **The interim state leaks the password.** A native `GET` puts `lp=<password>` into the URL, so the plaintext
   lands in browser history, the address bar, and the Next.js/edge access log. It is a pre-hydration race, but it
   is a credential-exposure path, and it is fixed by the same two-line change as the symptom.
3. **After hydration** the React handler runs, calls `e.preventDefault()`, `fetch`es the real endpoint, writes
   `amsdp_token` / `amsdp_user` (clearing `amsdp_branch`) into `sessionStorage`, and navigates to `/dashboard`.
   This works — which is why the page is "sometimes fine, sometimes dead": it depends on whether hydration has
   completed when the operator clicks.
4. The same page also triggers the React hydration warnings (#418/#423) recorded in §106, for an unrelated reason
   (a `sessionStorage`-seeded session read during render under `reactStrictMode`). They are a symptom of the same
   hydration boundary, not the cause of the dead click.

### 8.3 Minimal correction (proposal only — **not applied**)

`frontend/pages/login.js` is **the owner's uncommitted work** (`?? frontend/pages/login.js`), so this document
proposes and does not touch it. The minimum change, in that file only:

```js
const [ready, setReady] = React.useState(false);
React.useEffect(() => { setReady(true); }, []);
...
<form method="post" action="/login" onSubmit={h}>
  ...
  <button type="submit" disabled={!ready} ...>{ready ? t('homeL') : t('loading')}</button>
```

- `disabled={!ready}` makes a **pre-hydration click inert** — the button cannot submit the form, so the race
  disappears. (`Enter` pressed inside a text field can still trigger implicit submission in some browsers even when
  the submit button is disabled, which is why the second change is needed as well, not instead.)
- `method="post" action="/login"` makes any residual native submission a **POST to the same path** rather than a
  `GET` with the password in the query string: Next.js answers it with a method error instead of logging the
  credential, and the password never enters the URL.
- Nothing else changes: the fetch, the storage keys, the error element and the language toggle stay as they are.

**Verification that would prove it** (not performed, because it requires the owner's page to be finished, built
and deployed): load `/login` with JavaScript delayed, click the button, assert **no navigation and no `lu`/`lp`
query parameter**; then let hydration complete, click again, assert exactly one `POST /api/v1/staff/login` → 200
and a `login_attempts` row for success. A source-level guard test in the style of `tests/public-site.test.mjs`
(`disabled={!ready}`, `method="post"`, no `action=""`) can hold the fix in place.

**Not the cause, checked and excluded:** the API path (`/api/v1/staff/:path*` rewrite → `identity:8000`, confirmed
present and working), `lib/auth.js` storage keys (the same keys this document's evidence used successfully), and
the identity service (a direct `fetch` to the same endpoint with the same credentials succeeded during O-P3A6-10 —
which is what produced the session that made the one authorised transition possible).

---

## 9. Host Git reference discrepancy — diagnosis

### 9.1 What was observed

| Fact | Value | Source |
|---|---|---|
| Host `HEAD` | `203d368dcc6c003c59003fc922aff5028192b9c1` | `git rev-parse HEAD` in `~/amsdp` |
| Host `origin/hackathon-mvp` (local tracking ref) | `ed7239f3ddb4ec63fb01fb81d7c52f85c41ee714`, committer date **2026-11-30 12:28:55 +0000** | `git rev-parse origin/hackathon-mvp`, `git for-each-ref refs/remotes/origin/hackathon-mvp` |
| Host branch status | `## hackathon-mvp...origin/hackathon-mvp [ahead 174]` | `git status -sb` |
| Host remote URL | `git@github.com:shomonrobie/amsdp.git` | `git config --get remote.origin.url` |
| Workstation `git ls-remote origin hackathon-mvp` | `203d368…` | executed from `E:\amsdp` |

### 9.2 Cause: a stale remote-tracking reference, not divergence and not misconfiguration

`origin/hackathon-mvp` on that host is a **snapshot of what the remote looked like at the last fetch** — 2026-11-30.
Nothing has fetched since: the host's working tree and `HEAD` were advanced by fast-forward reconciliations (§15.2 B,
`FETCH_HEAD` asserted to a specific SHA and merged `--ff-only`), which update `HEAD` and the branch **without**
necessarily updating `refs/remotes/origin/*` for that branch. Consequently:

- `HEAD` = the published tip (`203d368`, confirmed independently by `ls-remote` from the workstation), so the host
  is **not** ahead of or behind the remote;
- the `[ahead 174]` in `git status` is **arithmetic against a 174-commit-old snapshot**, not a statement that 174
  unpublished commits exist;
- the remote URL is correct and reachable, so this is not a remote-configuration defect.

Three of the four facts agree (`HEAD` = `ls-remote` = deployed code); the fourth is a cache. **Nothing was fetched,
reset, reconciled or modified during this investigation**, per the task's §7 constraint; refreshing the reference is
a one-command act (`git fetch origin`) that belongs with the next authorised deployment under §15.2 step 2, not
with a read-only investigation.

### 9.3 Consequence for evidence, and the habit that prevents a repeat

Any host-side claim of the form "the host is N commits ahead" or "the host's `origin/hackathon-mvp` is X" must be
treated as **stale until a fetch has been performed**; the trustworthy identity checks are `git rev-parse HEAD` on
the host plus `git ls-remote` from a machine with network access. The runbook already asserts `FETCH_HEAD`; the
missing habit is to **report `refs/remotes/origin/*` only after a fetch, or not at all**. Recorded as an operational
note, not a defect: no behaviour depends on the stale ref, but a later reader of a report quoting it would be
misled.

---

## 10. Prioritised implementation plan

Dependencies are real: the demo-data exercise in §11 is invalidated by a redeploy unless **P0-1** lands first,
because the deployment that carries the fix is itself the deployment that would destroy an uploaded pack.

| Pri | Item | Why now | Depends on | Evidence it must produce |
|---|---|---|---|---|
| **P0-1** | **Persist pack assets** (D-1): `AMSDP_VOICE_PACK_ROOT=/var/lib/amsdp/voice-packs` on the `organization` service plus a named volume at that path; document the path in the runbook | Every other published-pack test is invalid without it, and it is the only defect that silently destroys data an operator created | — (a compose change; §15 covers the service recreate, but the volume addition should be approved as an infrastructure change — §13) | `docker compose config` shows env + volume; upload a 1-clip pack, recreate the container, `GET …/assets/…` still **200** |
| **P0-2** | **Server-side completeness rule** (D-4): mirror the required phrase set in `voice_pack_policy.validate_manifest` and refuse a pack that cannot announce | Prevents publishing an unplayable pack — the worst failure mode for a facility | — | Unit tests: a 1-asset pack fails validation naming the missing roles; the built-in catalogue passes |
| **P1-1** | **Terminal uses the resolved language** (D-2): read `language` from the narrow route's answer, pass it to `loadPublishedPack`, fall back to the UI locale only when the server says nothing | Without it a Bangla facility with an English browser still hears English — the defect O-P3A6-10 observed | — | A test that the loader receives the server's language; a browser run on a `bn`-configured facility with an `en` locale produces a `bn` delivery row |
| **P1-2** | **Reconcile the clip budget** (D-6): raise `MAX_PACK_CLIPS` to `MAX_PACK_ASSETS`, or refuse publication above 60 | Removes a silent "published but unplayable" state | — | A test binding the two constants; a publish-time refusal above the ceiling |
| **P1-3** | **Pack upload UI** (D-3): a create form (metadata + manifest + files) on `/voice-packs` calling `POST /api/v1/voice-packs` | The final product must not require `curl`; also what makes §11 repeatable by an operator | P0-1, else the upload is ephemeral | A UI test that creates a draft pack and sees it listed; a manual browser run |
| **P2-1** | **Server-stamped pack identity on the delivery** (D-7) | Makes the delivery record evidence rather than testimony | P1-1 (so the server's resolution is what the terminal speaks) | A test that a claim naming a foreign draft pack is refused, or is overwritten by the resolved selection |
| **P2-2** | **Login hydration fix** (§8.3) — *the owner's file; proposal only* | Closes a dead click and a password-in-URL path | owner's decision on `frontend/pages/login.js` | The two-step browser check in §8.3 |
| **P3** | **Housekeeping**: D-5 decision record, D-8 (`PUT` draft or remove `assert_mutable`), D-9 write order, D-10 version monotonicity, D-11 stale comment, D-12 server-side fallback reporting | Reduces future misreading; none blocks the demo | — | Per item |

---

## 11. Minimum live demo data changes to exercise a published organisation pack

**This section is a proposal. It authorises nothing.** Every step writes live business data, so it needs its own
Product Owner approval under `.clinerules` §15.3 (*live/demo business records*) — approval for one act is not
approval for the next.

**Target facility:** `demo-org-001` (the organisation every existing queue record belongs to); **language `en`**
(chosen because English audibility is already attested, so the experiment needs no second audibility first);
**persona `facility-1`, version 1**.

| # | Act | Data written | Undo |
|---|---|---|---|
| 1 | `POST /api/v1/voice-packs` as the organisation's `org_admin`, uploading **the existing built-in English clips** (the 14 clips the manifest declares under `frontend/public/audio/en/`, base64, carrying the manifest's own `playbackChecksum` values), metadata `id=facility-1-en-v1`, `language=en`, `voice_name=facility-1`, `description`/`personality` filled | 1 `voice_packs` row (`draft`); 14 asset files | leave the row; there is no delete route, by design |
| 2 | `POST /{id}/validate` then `POST /{id}/submit` | the row's status/validation fields; 2 audit rows (`voice_pack.validated`, `voice_pack.submitted`) | retire it, or leave it `pending_review` |
| 3 | `POST /{id}/approve` (note: "demo pack, audio identical to the built-in catalogue") then `POST /{id}/publish`, as `super_admin` | 2 audit rows (`voice_pack.approved`, `voice_pack.published`); `reviewed_by` / `published_by` set | `POST /{id}/retire` (row kept) |
| 4 | `PUT /api/v1/orgs/demo-org-001/announcement-config` body `{"voice_packs":{"en":"facility-1-en-v1"}}` | `organizations.config.announcement.voice_packs.en`; 1 audit row (`announcement_config.updated`) | `PUT` with `{"voice_packs":{"en":null}}` — the documented, audited way to clear an override |
| 5 | One authorised `waiting → called` transition on **one** named entry, then the panel's announcement, then the outcome | 1 history record, 1 `queue_announcement_deliveries` row, 3 audit rows | none — a queue call is a real business event and is not "undone"; choose the entry deliberately |
| 6 | Read back: `GET …/announcement-pack` → `voice_packs.en = facility-1-en-v1`; the delivery row's `voice_pack_id` = `facility-1-en-v1`; `GET …/assets/{file}` → **200** | nothing | — |

**Why re-upload the built-in clips rather than record new audio.** It takes audibility and content quality out of
the experiment: the only variable is *whether the pipeline resolves, serves and records an organisation-owned
published pack*. It also keeps the audio identical to what the Product Owner has already heard, so "it sounds the
same" is the **expected, correct** observation rather than a coincidence.

**Rollback position, and its limits.**

- Steps 1–3 are reversible by **retirement**, not deletion: the row and its audit trail stay and a retired pack is
  not selectable. That is the designed behaviour and the reason a published version is never overwritten.
- Step 4 is reversible in one audited `PUT` (`null` clears the override), returning the facility to the platform
  default — `no_voice_pack` today, therefore the built-in catalogue.
- Step 5 is **not** reversible and must not be presented as such. Its correct handling is to choose an entry whose
  call is harmless (a demo token), perform it once, and disclose it — as O-P3A6-10 did.
- The uploaded files remain on disk after rollback. **Under D-1 they would vanish at the next container recreation
  anyway** — which is exactly why P0-1 must precede this exercise, and why the exercise must state whether the
  volume was in place when it ran.
- **No** database restore, `down -v`, volume removal or truncation is part of any rollback.

**Preconditions before anyone runs it:** P0-1 landed and verified; a fresh database backup taken under §15.4 C and
verified; the queue-entry choice recorded *before* the call; the observer (the Product Owner) available to confirm
what is heard; and a written baseline of `voice_packs`, `queue_announcement_deliveries`, `audit_events` and
`queue_entries` by status, so the delta can be attributed exactly rather than approximately.

---

## 12. Governance and skill compliance (`.clinerules` §6)

**Applicable governance, by §4 routing row.** *Voice-pack / announcement* spans four rows, so four sets of documents
were applied: **Frontend UI** (`saas-frontend-ux.md` as adapted; the shared components and `frontend/lib/i18n.js`),
**Backend API** (`saas-application-security.md` as adapted; Business Rules Parts II–X), **Authentication / RBAC**
(`saas-auth-and-authorisation.md` as adapted; Business Rules §7–8; `backend/common/permissions.py`), and
**Multi-tenant data** (`saas-multitenant-data.md` as adapted; Business Rules §4–6; `backend/common/auth.py` scope
rules). As an investigation it also applied the **Documentation** row (§11, §12, the Docs Index) and, for the quoted
live reads, the **Docker/deployment** row (§13, §15).

**Skills.** **No skill package is installed** in this workspace (`.clinerules` §5: verified — no `.clinerules/skills/`,
no `.claude/skills/`, no repo `skills/`). No skill was used, none is claimed, and the governance documents plus source
evidence carried the work. This is stated because §6 requires the absence to be reported rather than glossed.

**`.clinerules` sections applied:** §1 precedence (the `REQUIRES PO DECISION` items were escalated, not taken), §3
non-negotiables (no secret was printed; no self-approval was granted; tenant rules were read, not re-invented), §7
evidence standard (every claim graded), §9 execution boundaries (read-only host work), §10/§12 document governance
(the Docs Index was read first and updated), §11 output placement, §13 database access (container-path `psql`,
SELECTs only), §15 deployment limits (nothing deployed).

**Tests executed, with real results:** backend **69 passed**; frontend **98 passed / 0 failed**; the dependency-free
policy runner **50/50**. Every PostgreSQL-backed voice-pack module is **unexecuted**, and is reported as unexecuted.

**Deviations / limits, stated plainly:** the DB-backed suite could not run (no approved test database, §13.5); no
browser run was performed in *this* task (the browser evidence belongs to O-P3A6-10 and is cited, not repeated); no
pack was created or published; the login fix is a proposal on the owner's uncommitted file; and the host's
remote-tracking ref was deliberately left stale (§9).

---

## 13. Decisions required, and what this document does not claim

**REQUIRES PO DECISION**

1. **D-5 · Publication authority.** Is the two-party workflow (facility submits, platform publishes) the intended
   product, or does a facility need a delegated reviewer so it can go live without platform staff?
2. **D-1 · Infrastructure scope.** Adding a named volume and `AMSDP_VOICE_PACK_ROOT` is a compose/infrastructure
   change. §15 authorises rebuilding and recreating *affected application services*; a new named volume is arguably
   more than that, so it is proposed and not assumed.
3. **§11 · Live demo data.** Creating one organisation pack, one configuration change and one queue call on the
   development/demo database needs explicit approval per §15.3, and one approval is not the next.
4. **§8.3 · The login file.** `frontend/pages/login.js` is the owner's uncommitted work; whether to apply the fix, and
   when, is the owner's call.

**NOT VERIFIED, and named as such**

- A published **organisation** pack being resolved, streamed and recorded — the whole point of O-P3A6-12.
- Cross-tenant isolation at the SQL level (only the DB-free route tests ran).
- Bengali audibility, and Bengali announcement behaviour on any terminal.
- That a pack survives a container recreation (it does not — D-1).
- Any browser behaviour of the `/voice-packs` screen in this task's session.

**Not claimed:** acceptance of anything (O-P3A6-1 stays open and NOT ACCEPTED; O-P3A6-12 stays open); that the
published-pack feature is finished; that the defect list is complete — it is what inspection found, and the
DB-backed suite remains the largest unread surface.

---

## 14. Evidence appendix

**Files inspected** (paths relative to `E:\amsdp`): `backend/organization/voice_packs.py`,
`backend/organization/voice_pack_policy.py`, `backend/organization/announcement_config.py`,
`backend/organization/Dockerfile`, `backend/organization/tests/*` (inventory + `test_voice_packs_api.py` header),
`backend/queuing/announcements.py`, `backend/queuing/announcement_policy.py`, `backend/common/models.py`,
`backend/common/test_safety.py`, `backend/conftest.py`, `backend/alembic/versions/a7c3f19d2b64_*`,
`c4d8e2a91f60_*`, `frontend/lib/announcements/{published-pack,voice-packs,segments,delivery}.js`,
`frontend/lib/voice-pack-admin.js`, `frontend/lib/voice-pack-audition.js`, `frontend/pages/voice-packs.js`,
`frontend/pages/login.js`, `frontend/components/queue/QueueAnnouncements.js`,
`frontend/components/voice-packs/PackAudition.js`, `frontend/next.config.js`, `frontend/Dockerfile`,
`frontend/public/audio/manifest.json`, `docker-compose.yml`, `scripts/que-006-w3-voice-config/check_voice_config.py`.

**Read-only host evidence** (2026-12-08, `ssh shomonrobie@192.168.68.108`):
`git rev-parse HEAD` → `203d368…`; `git rev-parse origin/hackathon-mvp` → `ed7239f…`;
`git for-each-ref refs/remotes/origin/hackathon-mvp` → `2026-11-30 12:28:55 +0000`; `git status -sb` → `[ahead 174]`;
`git config --get remote.origin.url` → `git@github.com:shomonrobie/amsdp.git`;
`docker compose exec db psql` SELECTs (delivery rows, entry status, audit tail, table counts, `alembic_version`);
`docker compose exec organization ls -ld /var/voice-packs` → absent; `docker compose exec frontend sh -c 'ls -d
/app/.next /app/out'` → `.next` present, `out` absent.

**No secret, token, password or connection string appears in this document** (§3, §12). The database was read through
the container's own client, which needs no password in an argument.









