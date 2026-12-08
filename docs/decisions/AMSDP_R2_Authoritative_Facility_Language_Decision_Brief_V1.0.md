# AMSDP — R-2: Authoritative Facility Language in Announcement Records
## Decision Brief and Design Options

**Document ID:** AMSDP-R2-AUTHORITATIVE-FACILITY-LANGUAGE
**Version:** 1.0
**Date:** 2026-12-08
**Author:** Cline (implementation agent)
**Status:** **STOPPED BY DESIGN** — no production code changed. Awaiting one Product Owner decision (§6, §11).
**Category:** Announcement configuration · queue delivery records · service boundary
**Supersedes:** nothing. Elaborates residual **R-2** raised in
`docs/implementation/AMSDP_P3A6_14_Facility_Language_Announcement_Verification_and_Delivery_Record_Addendum_V1.0.md` §7.2.
**Related:** O-P3A6-14 (published, `439eaf5`), O-P3A6-14 R-1 (published, `5c3bc3c` / `19cd2e0`), O-P3A6-1 (`GET /api/v1/orgs/{org_id}/announcement-pack`), O-P3A6-15 (`399d706`).

---

## 1. What the Product Owner decided

> `queue_announcement_deliveries.language` must represent the **server-resolved facility language actually
> used for the announcement**, not a client-supplied language claim.

The supported vocabulary remains `bn` and `en`. The client's value is to be preserved as a separately
disclosed `language_claim`, never as the authoritative field.

**This brief does not implement that decision.** It records why the decision cannot be honoured safely
within the constraints of this task, and what it will cost to honour it. Nothing below is a claim that the
work is done: the authoritative field still holds a validated *attestation*, exactly as R-1 left it.

## 2. What was asked of this task, and the escape clause it contains

The task required a trusted service-boundary mechanism, with these limits (abridged verbatim):

* "Do **not** read another service's database tables from inside the queue transaction."
* "Do not introduce migrations, schema changes, infrastructure changes, deployment, or new credentials
  without explicit approval."
* "If a safe trusted service-boundary solution cannot be implemented within the existing architecture,
  **stop and provide the options, risks, and recommended design.** Do not implement a cross-service
  database shortcut."

Sections 3–5 establish that no mechanism satisfies all of those limits at once. The escape clause is
therefore the correct response, and §6 is the requested recommendation.

## 3. The trace: who resolves the language, and who can see what

### 3.1 Where resolution happens — one pure function, one place

`backend/organization/voice_pack_policy.py:330-390`, the language half (`:354-357`):

```python
language = org.get("language") if org.get("language") in LANGUAGES else None
if language is None:
    language = (platform.get("language")
                if platform.get("language") in LANGUAGES else DEFAULT_LANGUAGE)
```

Three tiers, in order: **facility → platform → default**. The function is pure — it takes both
configuration blocks as arguments and reads nothing (`scripts/que-006-w3-voice-config/check_voice_config.py`
proves it without FastAPI, SQLAlchemy or a database). `LANGUAGES` / `DEFAULT_LANGUAGE` are declared once in
`backend/common/announcement_language.py` (R-1) and re-exported here.

### 3.2 How the resolved value is published

`backend/organization/announcement_config.py:406-464` — `resolved_pack_selection()` projects
`policy.resolve_config(...)` to four fields, and `GET /api/v1/orgs/{org_id}/announcement-pack` returns them,
gated on `PACK_SELECTION_CAPABILITY = "queue.view"` (`:396`). The terminal reads `language` from there
(`frontend/lib/announcements/published-pack.js`), and sends it back on the claim as `data.language`
(`backend/queuing/announcements.py:298-299`).

That loop is why the field is an **attestation**: the value originates on the server, but it travels
through the browser, and the server cannot tell an honest relay from an invented value.

### 3.3 Who can see the two inputs — the crux

| Input | Declared in | `__service__` | Read by the queuing service? |
|---|---|---|---|
| `organizations.config["announcement"]` | `common/models.py:31-33` (`Organization`) | `organization` | **Yes, already** — `queuing/priority.py:420-421` reads `Organization`; `queuing/placement.py:39,149` passes `org.config` into `common.config.get_queue_config` |
| `announcement_platform_config` | `organization/announcement_config.py:69-85` (**service-private model**, not in `common/models.py`) | `organization` | **No** — nothing outside `organization` references it |

`common/` holds **pure decisions, never another service's reads**: `common/config.py`,
`common/doctor_directory.py` and `common/announcement_language.py` all take `org_config=` as a *parameter*.
The reading is done by each service, in its own module, and passed in.

**So the facility tier is reachable and the platform tier is not.** A resolution that can see only the
facility tier is not the same function as `resolve_config`, and it does not preserve the precedence the
Product Owner's decision requires the record to reflect.

---

## 4. Three findings that block a safe implementation in this task

### Finding 1 — the platform tier is not optional in practice: the demo resolves entirely through it

`backend/seed/seed_demo.py:92-95` defines the demo organisation with **no `announcement` block**;
`DEMO_ORG["config"]` (`:115`) contains only `token_numbering`. Every seeded facility therefore resolves
`language` at tier 2 (platform) or tier 3 (default) — `DEFAULT_LANGUAGE = "bn"`.

The consequence decides the design: a resolution that can see only the **facility** tier would record `""`
("not known") for the entire demo dataset — for every announcement a demo operator hears — where today the
record carries a correct-by-relay `bn`. That is a regression in recorded truth introduced in the name of a
requirement it does not satisfy.

### Finding 2 — the queuing service cannot import the resolver: the checkout and the container disagree

`backend/app/main.py:1-13` is a documented **stub** (SEQ4-DEPLOY-D1): "AMSDP has no aggregate backend app" —
eight per-service FastAPI applications, each built from its own Dockerfile, and "`docker-compose.yml`
deliberately builds none of this module".

The images copy only their own service directory plus `common/`:

```
queuing/Dockerfile       COPY queuing/ ./       COPY common/ ./common/   CMD uvicorn main:app --port 8006
organization/Dockerfile  COPY organization/ ./  COPY common/ ./common/   CMD uvicorn main:app --port 8001
```

So `import organization.voice_pack_policy` from queuing **succeeds in this checkout and fails at container
start-up**. This is the lesson R-1 recorded (the reason `LANGUAGES` had to move to `common/`); repeating it
here would ship a service that crashes on boot while every unit test still passes.

### Finding 3 — no service-to-service channel exists, and each way to build one is out of scope here

| Needed | Present today? | Evidence |
|---|---|---|
| HTTP client in application code | **No** | no `httpx` / `requests` / `urllib` import in any `backend/*/*.py` route module; stdlib `urllib` appears only in compose *healthchecks* |
| A service address | **No** | `docker-compose.yml` has no service-URL variable; `AMSDP_PUBLIC_BASE_URL` is the browser-facing proxy, not a container address; `common/` reads only `AMSDP_JWT_SECRET`, `AMSDP_ENV`, `AMSDP_DB_*`, `AMSDP_DATABASE_URL`, `AMSDP_PUBLIC_BASE_URL`, `AMSDP_TRACKING_PEPPER`, `AMSDP_FACILITY_TZ` and the login-throttle limits |
| A cross-service signed assertion | **No** | `common/tracking_tokens.py` is opaque-random + database hash; `common/queue_tokens.py` is token numbering; `common/qr.py` only encodes. Nothing mints a claim for another service to verify |

Every route to a trustworthy value therefore adds something this task forbade without approval: a database
read across the boundary (forbidden outright), a dependency plus a deployment configuration change
(infrastructure), or a new signed-token type on the authentication surface (a security decision).


## 5. Options considered

### O-1 — Server-minted attestation verified by the queue service  *(recommended)*

| | |
|---|---|
| **Mechanism** | The organisation service already resolves the language and already answers the terminal on `GET /api/v1/orgs/{org_id}/announcement-pack` under `queue.view`. It additionally mints a short-lived signed assertion — `{iss: "organization", aud: "queuing.announcement", org, lang, iat, exp}` — signed with the **existing, already-shared** `AMSDP_JWT_SECRET`. The terminal relays it on the claim; the queue service verifies signature, audience, organisation binding and expiry, and records `lang`. |
| **Satisfies the decision?** | **Yes.** The value is produced by the service that owns the configuration, through its own precedence and its own gate. A client can withhold, drop or replay (within TTL) an assertion; it cannot *invent* one. |
| **New credential / dependency / schema / infra** | **None.** Same secret, same `jwt` library `common/auth.py` already imports, no table, no env var, no compose change. |
| **Failure behaviour** | Missing, expired, tampered or org-mismatched assertion → record `""` (the column's existing "not known"), disclose `language_claim` and `language_attestation: rejected` in the audit event. **Never** a substituted language. |
| **Cost** | ~6 files: `common/announcement_attestation.py` (new — mint + verify), `organization/announcement_config.py` (+1 response field), `queuing/announcements.py` (verify + record), `frontend/lib/announcements/published-pack.js` (retain), `frontend/lib/announcements/delivery.js` (relay), plus tests. |
| **Risk** | A new signed artefact type resting on an existing secret — needs a reviewer's blessing (§11 Q1). A terminal may replay within the TTL; acceptable, because the record describes what was spoken *at claim time* and the TTL bounds the staleness. |
| **Approval needed** | Product Owner acceptance of the token design — one answer to §11 Q1. |

### O-2 — The queue service asks the organisation service  *(viable; not first choice)*

| | |
|---|---|
| **Mechanism** | On claim, the queue service calls `GET /api/v1/orgs/{org_id}/announcement-pack` **forwarding the caller's own bearer token** (a delegated read: no new credential, no privilege escalation) and records the `language` it answers. |
| **Satisfies the decision?** | **Yes** — read from the owning service, at claim time. |
| **New infra** | A service address (`AMSDP_ORGANIZATION_URL` plus a `docker-compose.yml` entry) — an **infrastructure change requiring approval**. Stdlib `urllib` avoids a pip dependency. |
| **Failure behaviour** | Timeout / non-200 → `""` + `language_attestation: unresolved`, no substitution. |
| **Why not first** | It puts a **synchronous dependency on another service's availability inside the claim path** — the one path whose contract is "never blocks playback" (`announcements.py:1-55`) — adds ~1 RTT to every queue call, and makes the language record fail-open during an organisation-service outage. |

### O-3 — Read `organizations.config` / `announcement_platform_config` inside the claim  *(rejected — forbidden)*

Prohibited by this task, and correctly: it makes the queue service's append-only record depend on another
service's private schema (especially `announcement_platform_config`, which has no shared model), so any future
move of that table would silently break the announcement trail. **Not implemented.**

### O-4 — Move `AnnouncementPlatformConfig` into `common/models.py`  *(rejected — boundary laundering)*

A code move, not a migration — but it converts a service-private table into a "shared" one purely so the
queue service may read it. Ownership would not actually change: the boundary would be crossed with extra
steps and the record would stay coupled to the organisation service's schema. **Not implemented.**

### O-5 — A queuing-owned snapshot written by the organisation service  *(rejected — needs a migration)*

An `announcement_context` row per organisation, written on configuration change and read by queuing. Clean
eventual consistency and no claim-time coupling — but it needs **a migration (forbidden here)**, a second
writer for a resolved value (drift), and a staleness story. Revisit only if O-1 is declined *and* the platform
tier later moves.

### O-6 — Facility-only resolution, `""` whenever the platform tier is needed  *(rejected — Finding 1)*

Records "unknown" for every facility that inherits from the platform — which is the entire demo — while
presenting itself as authoritative. More honest than today's relay about its ignorance, but a net loss in
recorded truth, and it breaks the precedence the decision requires. **Not implemented.**

## 6. Recommended design (O-1), stated precisely enough to implement

**Contract.** `GET /api/v1/orgs/{org_id}/announcement-pack` gains one field beside the existing four:
`language_attestation`. `PACK_SELECTION_FIELDS` stays the four-field projection of `resolve_config`, and the
attestation is added by the route rather than by the policy layer, so "the terminal and the screen cannot
disagree" (`announcement_config.py:420-425`) still holds.

**Claims.** `iss="organization"`, `aud="queuing.announcement"`, `org` (organisation id), `lang` (a value in
`LANGUAGES`), `iat`, `exp = iat + 900` — one 15-minute consultation slot, not a session.

**Verification order, in the queue service.** signature → `aud` → `exp`/`iat` → `lang in LANGUAGES` →
`org == entry.organization_id`. Any failure is a *silent, recorded* rejection — never an exception that
blocks the claim: by then the announcement has already been spoken, and a language record must never break
playback (`.clinerules` §3: the recorded trail may not become a new failure boundary).

**Recording.** `language = <verified lang>`, else `""`. The `queue.announcement.requested` audit event carries
`language`, plus `language_claim` (the client's raw value, clipped and disclosed exactly as R-1 already does)
and, when relevant, `language_attestation: "rejected" | "expired" | "missing" | "org_mismatch"`. Append-only:
nothing is rewritten, and the claim's own value is never stored as the authoritative one.

**Semantics of the column after this change.** `language` becomes *"the language the facility was configured
to announce in, as resolved by the configuration owner, at claim time"*. Rows written before the change are
**attestations**, not resolutions. No DDL is required (the column is already nullable text), but the meaning
change must be recorded in the implementation report and in the model docstring, because historical rows
cannot be re-interpreted.

**Test plan — the eight cases this task listed, mapped.**

1. facility `bn`, claim `en` → record `bn`; audit discloses `language_claim: "en"`.
2. facility `en`, claim `bn` → record `en`; audit discloses `language_claim: "bn"`.
3. unsupported / malformed claims (`fr`, `EN`, `en-US`, `""`, non-string, over-long) → the claim cannot
   change the record; each is disclosed.
4. missing / expired / tampered / other-organisation attestation → record `""`, reason disclosed, claim
   still answers `201`.
5. tenant and facility isolation → an attestation minted for organisation A is refused on an entry of
   organisation B (negative control at the boundary, not in the browser).
6. delivery-record `language` and the separately disclosed `language_claim` asserted together.
7. audit payload correctness — exact keys, and no `language_claim` when the two agree.
8. regressions: the published O-P3A6-14 and R-1 suites, the queue announcement suites, the drift guards.

**Negative control (the one that must exist).** A claim carrying `language: "en"` and **no** attestation,
against a `bn` facility, must store something that is **not** `en`. That single assertion is what makes the
Product Owner's decision *tested* rather than merely asserted.

**Why not simply reject an unsupported claim with 422** (considered and rejected again here): the announcement
has already been spoken by the time the claim is posted, so a 422 would refuse to record a real event. `""`

## 7. What was deliberately not done

* **No production code changed.** `backend/queuing/announcements.py`, `backend/organization/announcement_config.py`,
  `backend/common/announcement_language.py` and the frontend announcement modules are byte-unchanged by this task.
* **No cross-service database read** was added, and none was proposed as an implementation shortcut (O-3, O-4).
* **No dependency, container image, environment variable, compose entry, migration, schema change, credential,
  host change, restart, seed, reset or cleanup** was performed.
* **No live announcement was posted**, no queue state was transitioned, and no business record was written.
* **The `transport` vocabulary was not touched** (declared out of scope for this package).
* **The work is not marked ACCEPTED.** Acceptance remains the Product Owner's decision, and no part of the
  requirement is claimed as met.

## 8. Verification performed in this task

Commands were run from `E:\amsdp` on the Windows workstation and their output captured to files, then read
back (the previous session's inline capture returned empty). **All figures below are observed output, not
carried forward from an earlier report.**

| # | What | Command | Observed result |
|---|---|---|---|
| 1 | R-1 claim-language suite (pure) | `python -m pytest tests/test_announcement_claim_language.py -q` from `backend/` | **10 passed in 0.05s** |
| 2 | Voice-config decision-layer runner | `python scripts/que-006-w3-voice-config/check_voice_config.py` | **50 tests, 50 pass, 0 fail** |
| 3 | Four announcement suites (`announcement_delivery_reference_contract`, `doctor_name_announcement_policy`, `organization/test_announcement_pack_read`, `queuing/test_queue_doctor_name_announcement`) | `python -m pytest … -q` after `_tools/amsdp_test_db_env.ps1` | **88 passed, 3 warnings in 14.07s** |
| 4 | Five frontend announcement / voice-pack suites | `node --test tests/queue-announcement-voice-packs.test.mjs tests/voice-pack-{admin,upload,audition,versions}.test.mjs` | **79 tests, 79 pass, 0 fail, 0 skipped** |
| 5 | Published revisions | `git log --oneline -3`, `git rev-parse HEAD` | `19cd2e0` (HEAD) → `5c3bc3c` (R-1) → `5cb2a52` — matches the record |
| 6 | Deployed revision, read-only over SSH (`.clinerules` §13.4) | `ssh … 'cd /home/shomonrobie/amsdp && git rev-parse HEAD'`; `git ls-remote origin hackathon-mvp` | host `c251b6e` vs `origin` `19cd2e0` — **7 commits behind** |

**227 announcement-related tests executed, 227 passed** (10 + 50 + 88 + 79).

### 8.1 Three environment findings, observed today

**(a) The test database gate is now operative.** A bare `pytest` is refused:

> "refusing a test session against 'amsdp': it is a reserved database (RESERVED_DATABASES) … Point the suite
> at a dedicated test database: `_tools/amsdp_test_db_env.ps1` sets `AMSDP_DATABASE_URL` and the three keys
> for `amsdp_test`."

That guard is the §13.5 / D-PICK-2 protection working as designed, and the sanctioned path it names exists.
Suites 1 and 3 above were executed through it, against the dedicated `amsdp_test` database on
`192.168.68.108:5433`. This is a change from the earlier record, which reported the DB-backed announcement
tests as *unexecuted* behind the D-2 gate: **today they execute.** No database was created, migrated, seeded,
reset or dropped, and no credential was printed.

**(b) The working tree is *not* clean, and it is not mine.** `git status --short` shows modified
`frontend/components/AppShell.js`, `frontend/components/ui/Alert.js`, `frontend/lib/auth.js`,
`frontend/pages/_app.js`, `frontend/pages/index.js` (+12/−48), and untracked public-website work
(`frontend/components/public/`, `frontend/lib/public/`, `frontend/pages/public/`, `frontend/pages/login.js`,
`frontend/styles/public.css`, `frontend/tests/public-site.test.mjs`,
`docs/implementation/AMSDP_PUBLIC_WEBSITE_IMPLEMENTATION_REPORT.md`,
`docs/audit/AMSDP_Master_Programme_Reconciliation_Audit_V1.0.md`,
`docs/plan/AMSDP_Remaining_Work_Implementation_Plan_V1.0.md`), plus the pre-existing stray repository-root
artefact `s -ExecutionPolicy RemoteSigned) ; …`.

That is a second work stream in flight. Per `.clinerules` §9 and §14.2 it was **left untouched and unstaged**:
this package's commit contains only the three documentation files named in §12. The earlier session's claim
that the tree was clean is **not** reproduced and is corrected here.

**(c) The deployment is behind publication.** A read-only SSH check (`git rev-parse HEAD` on
`/home/shomonrobie/amsdp`) reports **`c251b6e`** — the O-P3A6-13 bind-mount fix — while `origin/hackathon-mvp`
is **`19cd2e0`**: the host is **7 commits behind**. O-P3A6-14 (announce in the facility's language), O-P3A6-15
(voice-pack upload) and **R-1** are therefore *published but not deployed*. This package deployed nothing
(deployment is out of scope here), but the owner should know that the facility-language behaviour verified in
the last three packages **is not what the demo host is running**.

### 8.2 Files this package touches

Three, all documentation; no source file changed:

```
docs/decisions/AMSDP_R2_Authoritative_Facility_Language_Decision_Brief_V1.0.md   (new)
docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md                          (§114)
docs/governance/AMSDP_Docs_Index_V1.0.md                                         (Revision 160)
```

## 9. Governance and Skill Compliance

**Domains routed (`.clinerules` §4).** Queue / scheduling / workflow transitions; audit and data integrity;
backend API; multi-tenant org/branch isolation; documentation. Rows applied: the queue, audit and backend
rows (Business Rules Parts V-X, `saas-observability.md` adapted, `saas-multitenant-data.md` adapted,
`backend/common/audit.py`) and the documentation row (§11 / §12).

**Documents used, and how.** `.clinerules` (§1 precedence, §2 routing, §3 non-negotiables, §7 evidence
standard, §9 boundaries, §11 output location, §12 reading policy, §13 environment, §14 git authority);
`docs/governance/AMSDP_Docs_Index_V1.0.md` (targeted search for the announcement and language rows);
the published O-P3A6-14 addendum that raised residual R-2; and the code cited in §3 and §4 of this brief,
each read in this session rather than recalled.

**Skills.** None installed, and this was re-verified in this session, not assumed:
`.clinerules/skills`, `.claude/skills` and a repository `skills/` all resolve to **False** (`.clinerules` §5).
No skill was used, and none is claimed.

**Evidence grade (§7).** Nothing here is IMPLEMENTED or VERIFIED as a capability change, because no code
changed. What is VERIFIED is narrower and is stated as such: the 227 tests in §8 were executed in this tree
today and passed, and the revision history was read from Git. The requirement itself remains **NOT
IMPLEMENTED** and **NOT ACCEPTED**.

**Deviations and honest limitations.**
1. The task asked for an implementation; this package delivers a decision brief instead, invoking the
   task's own escape clause (§2). The reason is evidence in §4, not preference.
2. Business Rules V1.0 Parts V-X were **not** re-read for this brief. No business rule changes under any
   option (the vocabulary stays `bn`/`en`, precedence stays facility, platform, default), so the brief rests
   on the code and the owner decision; if the Product Owner reads a business rule differently, that rule wins.
3. Suite 1 is a pure suite but was run through the test-database environment script because the session guard
   refuses to start a pytest session otherwise. It opens no connection, so the database target does not affect
   its result; it is reported transparently rather than described as "no database involved".

## 10. Risks and the decision this needs

**Q1 (the only blocking question).** Approve **O-1** — a server-minted, short-lived attestation signed with
the existing shared `AMSDP_JWT_SECRET`, verified by the queue service — as the mechanism for R-2?
*Answer: yes / no, prefer O-2 / no, redesign.*

**Q2 (if O-1 is declined).** O-2 needs an infrastructure change: one service address variable plus a compose
entry. That is outside this task's authority and outside §15's routine-deployment authority; it needs its
own approval.

**Q3 (applies to either option).** Confirm the column's meaning change is acceptable: rows written before the
change are attestations, rows after are resolutions, and **no historical row is rewritten** (no DDL, no
backfill). If a backfill is wanted, it is a data operation needing separate approval.

**Q4 (defect noticed, out of scope).** `frontend/lib/announcements/delivery.js:107` posts
`language: descriptor.language === 'en' ? 'en' : 'bn'` — the terminal itself coerces anything unexpected to
`bn` before sending. Under any R-2 design that coercion is harmless (it can no longer influence the record),
but it does mean the disclosed `language_claim` will rarely show a genuinely malformed value in production.
A negative-control test must therefore post a raw malformed body, not go through that helper.

**Risks that remain whichever option is chosen.**
* Any design here makes the *record* authoritative; it does not make the *spoken* language authoritative.
  A terminal that speaks the wrong language and then claims correctly still produces a truthful record of the
  claim, not of the audio. That gap is a frontend/device concern (O-P3A6-14's live-Bangla limitation), not one
  R-2 can close.
* Replay inside the TTL: bounded, documented in O-1, and not distinguishable from an honest late claim.

## 11. What this package leaves open, untouched

| Item | State after this package |
|---|---|
| **R-2 itself** | **Decided by the Product Owner; not implemented.** This brief is the whole of the deliverable. |
| `transport` vocabulary (R-3 follow-up) | Untouched, deliberately. Not begun. |
| Live announcement POST / browser verification | Not performed. No live call was made in this task. |
| Deployment, restart, container work | None performed by this package. Read-only observation (§8.1c): the Ubuntu host is at `c251b6e`, **7 commits behind** `origin` `19cd2e0`, so O-P3A6-14, O-P3A6-15 and R-1 are published but **not deployed**. Deploying them is a §15 act, not part of this package. |
| PostgreSQL-backed destructive tests | Not run against `amsdp`. Announcement suites ran against `amsdp_test` only. |
| The in-flight public-website work stream | Left byte-identical and unstaged (see §8.1b). |
| Stray repository-root artefact `s -ExecutionPolicy RemoteSigned) ; …` | Left in place; not deleted, not staged. |

## 12. Grade, location, and change log

**Grade: decision brief complete; requirement NOT IMPLEMENTED; NOT VERIFIED live; NOT ACCEPTED.**
227 announcement-related tests executed and passed today (§8); no production code, schema, credential,
infrastructure or business record was changed.

**Location (`.clinerules` §11).** Written to `docs/decisions/` — the established folder for owner-facing
decision briefs (precedent: `AMSDP_O-MP33-7_Announcement_Delivery_Reference_Decision_Brief_V1.0.md`,
`AMSDP_O_DRW03_1_Branch_Switch_Reason_Decision_Brief_V1.0.md`). This document was **created**, not moved;
no migration and therefore no manifest entry. Registered in `docs/governance/AMSDP_Docs_Index_V1.0.md` and
in `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` §114 in the same package.

| Version | Date | Change |
|---|---|---|
| 1.0 | 2026-12-08 | First issue. Records the stop, the trace, six options with risks, the recommended design (O-1) with its contract, failure behaviour and test plan, the verification actually performed, and four questions for the Product Owner. |




