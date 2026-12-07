# AMSDP — O-P3A6-1: a `queue.view`-gated published-pack read, and a fallback that stops calling a live tenant missing

**Implementation report — V1.0**

| | |
|---|---|
| **Date** | 2026-12-07 |
| **Work package** | **O-P3A6-1**, resolved by the owner's **Option B**: a *narrow* published-pack read route rather than widening `org.read` |
| **Implementation commit** | **`ea632741c852d846d74c0daab70e09ee97e89d22`** (`feat(queue): read the published pack with queue.view, and stop calling a live tenant missing (O-P3A6-1)`), published to `origin/hackathon-mvp` |
| **Predecessor** | **P3-2 / A-6** (`docs/implementation/AMSDP_P3_2_A6_Published_Voice_Pack_and_Track_Language_Implementation_Report_V1.0.md`), which built the terminal-side consumer and *raised* O-P3A6-1 without taking it |
| **Status at the time of writing** | **IMPLEMENTED · TESTED · PUBLISHED.** **DEPLOYED: no.** **VERIFIED: no** — no browser run, no authenticated session, no audio heard. **NOT ACCEPTED** |
| **Written to** | `docs/implementation/` per `.clinerules` §11 |

---

## 1. The defect, stated precisely

P3-2 / A-6 gave the queue terminal a consumer of the **published** voice pack. It could still not use it, for the
two desk roles that actually operate the terminal, and for two independent reasons:

1. **The only route that says which pack is in force is the configuration screen's route.**
   `GET /api/v1/orgs/{org_id}/announcement-config` is gated on **`org.read`**
   (`backend/organization/announcement_config.py`), and `org.read` is held only by `super_admin` and `org_admin`
   (`backend/common/permissions.py`; mirrored in `frontend/lib/auth.js`). `branch_admin`, `receptionist`, `doctor`
   and `assistant` all hold **`queue.view`** and **no** `org.read`.
2. **The panel pre-gated on the same capability in the browser.** `QueueAnnouncements.js` asked for the pack only
   when `can('org.read', user)` was true, so for those four roles it issued **no request at all**.

The result was correct-but-useless silence: the built-in catalogue was spoken, and the descriptor said
**`no_organization`** — which is false. The session *had* an organisation; it simply was not allowed to read the
configuration screen. A diagnostic that misnames the cause sends the next person who investigates the terminal to
the wrong place.

The audio itself was never the problem: pack manifests and assets are already gated on `queue.view`
(`GET /api/v1/voice-packs/{id}/manifest`, `/assets/{path}`), so a desk role may stream a published pack and may not
learn which one is configured.

## 2. The decision this implements

`O-P3A6-1` offered three outcomes. The owner chose **Option B — a narrow, read-only route**:

> Give the terminal a `queue.view`-gated read that answers **only** "which pack is in force, and why", exposing none
> of the configuration screen's management surface.


## 3. What was built — backend

One additive change to `backend/organization/announcement_config.py` (**+94 lines**, nothing existing altered):

| Piece | What it is |
|---|---|
| `PACK_SELECTION_CAPABILITY = "queue.view"` | a **named constant** for the gate, so the capability is greppable and testable rather than a string literal inside a decorator |
| `PACK_SELECTION_FIELDS = ("language", "voice_packs", "sources", "warnings")` | the **whole** response contract, as data |
| `resolved_pack_selection(config, rows)` | projects `voice_pack_policy.resolve_config(...)` down to those four fields — the projection is server-side, not a client-side discard |
| `GET /api/v1/orgs/{org_id}/announcement-pack` | `get_organization_pack_selection()`, `Depends(require_permission(PACK_SELECTION_CAPABILITY))` |

Reused, not re-implemented:

- **`_scoped_org`** — the existing tenant resolution. A foreign `org_id` is the established **non-disclosing 404**
  (`{"detail": "organization not found"}`), never 403; the platform role's cross-organisation branch is unchanged.
- **`_visible_pack_rows`** — the same pack visibility query the configuration screen uses (the organisation's own
  packs plus platform packs released to organisations). The new route cannot see a pack the screen could not.
- **`voice_pack_policy.resolve_config`** — the same precedence the screen shows (organisation → platform → built-in
  → none), so the terminal and the screen cannot disagree about which pack is in force.

The response is exactly `{language, voice_packs, sources, warnings}`. Deliberately **absent**: `available_packs`,
`updated_by`, `updated_at`, `organization`, `organization_id`, `platform`, `resolved`, and every other
configuration-management field. The route is read-only: it opens a session, reads, and writes nothing of its own —
denials are still recorded by the shared denial-audit path, exactly as for every other route.

**The existing configuration GET and every configuration write keep their authorization unchanged.** `GET
.../announcement-config` still requires `org.read`; the write and rollback routes still require `org.manage`. The
new route is a *sibling*, not a replacement, and it grants nothing on the screen it sits beside.

## 4. What was built — frontend

`frontend/lib/announcements/published-pack.js`

- `announcementConfigPath` → **`announcementPackPath`**, pointing at the narrow route. The old name is gone, so no
  call site can silently keep reading the configuration screen.
- Pack selection is the **server's**; the client-side re-derivation of precedence was removed. A second copy of the
  rule could disagree with the server, and the disagreement would be invisible.
- A **new reason, `no_request`**, and a `status` field on every descriptor, so a skipped read, a refusal and a
  failed read are three different, truthful facts.
- The built-in catalogue remains the fallback of last resort for **every** outcome.

`frontend/components/queue/QueueAnnouncements.js`

- The `can('org.read', user)` precondition is **removed**; the read is attempted whenever the session carries an
  organisation. The now-unused `can` import went with it.
- The default descriptor reason is truthful again: `organizationId ? 'no_request' : 'no_organization'`.
- New `packInfo` state (returned by the panel's hook), rendered as **`data-pack-reason`** and
  **`data-pack-source`** on the existing `announce-pack` element: inspectable by whoever diagnoses the terminal,
  never rendered as diagnostic text to a patient, and no new visible copy or i18n key was added.

## 5. The fallback diagnostic contract

| Reason | Meaning |
|---|---|
| *(none — ready)* | a pack was resolved and the terminal speaks it |
| `no_organization` | **only** when the session genuinely carries no organisation |
| `no_request` | an organisation exists, but no read was made |
| `no_config_permission` | the narrow route answered **401 / 403** |
| `config_unreadable` | network failure, **5xx**, **404**, or a malformed body |
| `no_published_pack`, `manifest_unreadable`, `assets_unavailable`, `pack_too_large` | unchanged meanings from P3-2 / A-6 |

Fallback behaviour is unchanged in kind: the terminal stays usable on the built-in catalogue rather than failing,
and the *reason* now travels with it.

## 6. Authorization and tenant scope — what did *not* change

| Boundary | Evidence |
|---|---|
| The permission matrix | `backend/common/permissions.py` is **not in the commit**; no role gained `org.read`, and no role gained or lost `queue.view` |
| The frontend permission mirror | `frontend/lib/auth.js` is **not in the commit** |
| Cross-tenant reads | the new route uses `_scoped_org`, so a foreign organisation answers **404**, non-disclosing, and the denial is audited by the shared path |
| Platform cross-organisation read | unchanged — the platform branch of `_scoped_org` still applies |
| Configuration management | `GET .../announcement-config`, the write route and rollback keep `org.read` / `org.manage` |
| The tenant key | `organization_id`, still the only tenant column |
| Schema | no migration, no DDL, no seed in the commit |

## 7. Tests executed — and their real outcomes

Run on the Windows workstation against the **committed** content of `ea63274`.

| Suite | Command | Result |
|---|---|---|
| New backend module (database-free) | `python -m pytest organization/tests/test_announcement_pack_read.py -q` | **18 passed** |
| With the pack policy suite | `python -m pytest organization/tests/test_voice_pack_policy.py organization/tests/test_announcement_pack_read.py -q` | **68 passed**, 1 warning, **0.93 s** (re-run 2026-12-07 ~11:00Z to confirm on the publication tree) |
| Voice-configuration checks | `python scripts/que-006-w3-voice-config/check_voice_config.py` | **50 passed** |
| New frontend module | `node --test tests/queue-announcement-pack-read.test.mjs` | **18 tests, 18 pass** |
| Announcement suites together | `node --test tests/queue-announcement-pack-read.test.mjs tests/queue-announcement-published-pack.test.mjs tests/queue-announcement-voice-packs.test.mjs tests/queue-announcements-boundary.test.mjs` | **50 tests, 49 pass, 0 fail, 1 skipped** (the pre-existing `next/dist/build/swc` JSX-compile skip), 181 ms — re-run 2026-12-07 ~11:00Z |
| Whole frontend tree | `npm test` | **977 tests, 975 pass, 0 fail, 0 cancelled, 2 skipped** (measured in the implementation session) |
| Production build | `npm run build` | **exit 0**, `Compiled successfully` |

The backend module is deliberately **database-free**: it exercises the projection, the capability constant, the
field list, the 404 scoping and the reason contract with fixtures, so it can run on a workstation that must not
touch `amsdp` (`.clinerules` §13.5). No pre-existing test changed verdict, and none was deleted, skipped, renamed or
loosened.

## 8. Tests deliberately **not** executed

- **`backend/organization/tests/test_voice_packs_api.py`** — it creates organisations, staff and packs, and purges
  them. Pointed at `amsdp` it would delete development data and append to the append-only audit trail. There is no
  approved dedicated test database (§13.5, and the reuse plan's five gates are still unmet), so the module stays
  **unexecuted** and is reported as unexecuted — never as passing.
- **PostgreSQL-backed coverage of the narrow route itself** (real rows; an unreleased platform pack excluded; a
  foreign tenant's pack absent) — the same obstacle. Recorded as an open item in §10.

## 9. Files changed

| File | Change |
|---|---|
| `backend/organization/announcement_config.py` | **+94** — the constants, the projection helper and the new route |
| `backend/organization/tests/test_announcement_pack_read.py` | **new** — 408 lines, 18 database-free tests |
| `frontend/lib/announcements/published-pack.js` | **rewritten** — narrow path, server-resolved selection, honest reasons |
| `frontend/components/queue/QueueAnnouncements.js` | **+66 / −14** — precondition removed, truthful default reason, inspectable descriptor |
| `frontend/tests/queue-announcement-pack-read.test.mjs` | **new** — 281 lines, 18 tests |
| `frontend/tests/queue-announcement-published-pack.test.mjs` | **updated** — 170 lines changed to the corrected contract |

Six files, **+1 035 / −141**. Nothing else in the tree belongs to this work package.

## 10. Limits and open items

- **`O-P3A6-6` — runtime verification outstanding at publication.** Nobody had opened the terminal in a browser
  against a deployed host when this report was written. *Deployment and its verification are recorded in **§13
  below**, and in register **§106**.*
- **`O-P3A6-7` — PostgreSQL-backed narrow-route coverage** (§8): deferred until an approved test database exists.
- **`O-P3A6-8` — a platform pack withdrawn with `POST /{pack_id}/availability`** can strand a tenant whose
  configuration still names it: the selection then resolves to the built-in catalogue with a warning rather than an
  error. Pre-existing behaviour, not introduced here, and deliberately untouched.
- **`O-P3A6-9` — record entry.** This report and register **§105** were written *after* the code was published
  (`ea63274`), because the implementation commit could not carry its own SHA (§93 / §100–§104 precedent).
- **`O-P3A6-10` — a real queue announcement not triggered during verification** (it writes a delivery row; the
  deployment task's §1 forbids modifying live business records while its §6.1 asks for the announcement). Needs one
  explicit line of approval, or an isolated test tenant.
- **`O-P3A6-11` — human audibility unattested.** Playback is proven programmatically (`readyState 4`,
  `currentTime` reaching `duration`, no error); no person heard it.
- **`O-P3A6-12` — the *published-pack* path is unexercised on the host**, because `voice_packs` is empty there and
  creating/uploading/publishing a pack is a business write requiring separate approval.


## 11. Governance and skill compliance

- **Authority.** `.clinerules` §1 precedence was applied: the owner's Option B decision (an approved business rule)
  over generic SaaS convention; verified runtime state (the route's actual decorator, the actual permission matrix)
  over any remembered claim.
- **Domains routed (§4).** *Backend API/service endpoints* and *authentication, RBAC, permissions* — the listed
  governance documents (`saas-auth-and-authorisation.md` as adapted, Business Rules §7–8) plus
  `backend/common/permissions.py` and the M2 security report; and *frontend UI* for the panel change
  (`saas-frontend-ux.md` as adapted, shared components, `frontend/lib/i18n.js`).
- **Skills.** **No skill package is installed in this workspace** (`.clinerules` §5), so no skill was used and none is
  claimed. The governance documents listed above were the material.
- **Non-negotiables (§3) observed.** No secret, token or credential in any file, log or message. Server-side
  enforcement only — the browser gate was *removed*, not replaced with another browser gate, and the route enforces
  `queue.view` itself. Cross-tenant access fails closed with **404**. One tenant key. No audit rewrite. No ad-hoc
  schema change (none was needed).
- **Execution boundaries (§9).** No destructive Git operation; no database write; the owner's uncommitted work was
  preserved and left unstaged.
- **Evidence standard (§7).** IMPLEMENTED (the route is mounted — confirmed through the application's OpenAPI paths —
  and the module is imported by the panel). TESTED (the suites in §7 actually ran, with the counts shown). VERIFIED:
  **no**.

## 12. Status

**IMPLEMENTED · TESTED · PUBLISHED.** **DEPLOYED: no. VERIFIED: no. NOT ACCEPTED.**

## 13. Addendum — deployment and runtime verification (2026-12-07)

Written after the record in §1–§12, and superseding nothing: §1–§12 stand as the state at publication. This
addendum records what happened next, under the Product Owner's standing deployment authority (`.clinerules` §15).

**Transport and source.** The Ubuntu host has no GitHub key (the long-standing **O-F1-2**), so the published commit
travelled by the route the register already establishes: an **anonymous HTTPS fetch** of `hackathon-mvp`, with
`FETCH_HEAD` asserted to equal **`a155000cc65fc6c577b0eb406375130e3e8f748d`** *before* any merge, then `git merge
--ff-only` → `Updating e4c4796..a155000`, **Fast-forward**, 20 files. No force-push, no reset, no clean; the host's
three owner-only untracked paths were preserved and re-checked afterwards.

**Backup (safeguard C).** `_tools/pg_backup.sh /home/shomonrobie/amsdp-backups` →
`amsdp_amsdp_20261207-170201.sql.gz`, **1,808,725 B**, `gzip -t` **OK**, SHA-256
`a66813d1e96f1bab0e00a808b59659a8af37c9e827587cddd44846f0af6e8a1f`, outside the repository tree, row-count spot
check `organizations=421 · patients=2994` equal to the pre-deployment read.

**Deployment, in the mandated order.** Images `amsdp-organization:pre-a155000` and `amsdp-frontend:pre-a155000`
were tagged for rollback. Then:

1. `docker compose build organization` → built; `up -d --no-deps organization` → recreated, **healthy**,
   `/health/ready` **200**, and the service's own OpenAPI now advertises
   `/api/v1/orgs/{org_id}/announcement-pack` with **`get` only** — the route is mounted on the deployed build.
2. Only after that: `docker compose build frontend` (`Compiled successfully` in the build log);
   `up -d --no-deps frontend` → recreated, **healthy**, `http://127.0.0.1:3100/` **200**.

The other eight services were never rebuilt or recreated (uptimes unchanged: `db` 4 days, `audit`/`doctor`/`patient`
3 days, `identity`/`queuing`/`scheduling`/`appointment` 23 hours) and every container reports
`RestartCount 0`. No migration, seed, reset, `.env` or credential change; `db` untouched.

**Runtime API verification (deployed host).** Logging in through `identity` and calling the narrow route for each
role's own organisation:

| Role | Login | `GET …/announcement-pack` | Keys returned |
|---|---|---|---|
| `receptionist` | 200 | **200** | `language, sources, voice_packs, warnings` |
| `branch_admin` | 200 | **200** | same |
| `org_admin` | 200 | **200** | same |

`available_packs`, `updated_by`, `updated_at`, `organization`, `organization_id`, `platform` and `resolved` were
**absent in all three** responses. Content for `demo-org-001`: `language='bn'`, `sources={'bn':'none','en':'none'}`,
`voice_packs={'bn':null,'en':null}`, and a `no_voice_pack` warning per language — correct, because this host has
**no voice pack at all** (`voice_packs` count 0) and therefore nothing published to select.

**Browser verification (real Chrome, headless, CDP).** `/queue` loaded for a `receptionist` session and for a
`branch_admin` session, on `http://192.168.68.108:3100`:

- `[data-testid="announce-pack"]` present, `data-pack-reason="no_published_pack"`,
  `data-pack-source="builtin"`, text naming the built-in pack in force (`platform.bn.draft.v1`).
- The page's only `/api/v1/orgs` call was **`/api/v1/orgs/demo-org-001/announcement-pack` → 200**.
  **`announcement-config` was never requested** — the receptionist obtained the selection with `queue.view`.
- A **trusted CDP click** on `audio-activation` created the real player for
  `/audio/en/phrase/room-suffix.mp3` and played it to completion (`readyState 4`, `currentTime 0.3` of
  `duration 0.3`, `error` null), and the control then read "audio on". The media path is the built-in catalogue,
  because no published pack exists (§ above).
- React hydration errors (#418/#423) appeared on `/queue`. The **same three** appeared on `/dashboard` — a page
  this work package does not touch and which makes no pack request — under the same session-seeding method
  (a `sessionStorage` session written after server render). They are **pre-existing and harness-induced**, not
  caused by this change, and are recorded rather than excused.

**Post-deployment data state.** `alembic_version` = `d1a4c7e92b38`, **unchanged**. Counts identical to the
pre-deployment read: organizations 421, branches 268, staff 1748, patients 2994, appointments 2388, queue entries
53, `voice_packs` 0, `queue_announcement_deliveries` 2, `audit_events` **21100**. **Audit rows since 10:45Z: 0** —
the logins, the API calls and the deployment itself wrote nothing to the audit trail, and no denial was generated.

**Deliberately not performed.**
- **A live cross-organisation probe** — it would write a denial-audit row; the automated tests already cover the
  404.
- **Live 403 probes against `/announcement-config`** — same reason; static inspection and the suites cover it.
- **Triggering a real queue announcement** (which creates a delivery row): register **§106** records why this was
  left open rather than guessed (**O-P3A6-10**).
- **Human audibility** — programmatic playback is proven, but no human ear and no speaker attestation exist here
  (**O-P3A6-11**).

**Grade after this addendum.** **DEPLOYED: yes** (both services, in the mandated order, healthy). **VERIFIED: in
part** — the deployed route, its authorization, its response shape and real audio playback are evidenced on the
host and in a browser; the *published-pack* path and the *announcement delivery* path remain unverified for the
reasons above. **NOT ACCEPTED.**




Rejected alternatives, for the record: **Option A** (widen `org.read` to the desk roles) would have handed the
terminal the whole organisation-configuration read; **Option C** (accept the silence) would have left every
non-administrator terminal permanently on the built-in catalogue.

**No permission matrix, role constant, route guard or frontend permission mirror was changed.** The route is a new
consumer of capabilities that already existed; nothing was delegated, and no second tenant or organisation column
was introduced.
