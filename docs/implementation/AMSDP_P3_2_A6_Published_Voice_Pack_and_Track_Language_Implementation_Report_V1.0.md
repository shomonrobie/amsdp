# AMSDP — P3-2 / A-6: the queue terminal speaks the published voice pack, and the tracking page gains a real language control

> **Task ID:** `AMSDP-P3-2-A6-PUBLISHED-PACK-AND-TRACK-LANGUAGE-2026-12-07`
> **Date:** 2026-12-07 · **Branch:** `hackathon-mvp` · **Base revision:** `4be1f27fcdf7cbcdc7ffff2160b04f925d380fc5`
> **Scope:** `frontend/` only — one new module, four files edited, two test modules. **No** backend change, no
> migration, no seed, no database act, no deployment.
> **Evidence grade (`.clinerules` §7):** **IMPLEMENTED · TESTED · NOT VERIFIED · NOT ACCEPTED.**
> Written under `.clinerules` §2 (routing), §3 (non-negotiables), §6 (this compliance section), §7 (evidence
> standard), §9 (execution boundaries), §11/§12 (documentation) and §14 (publication). Nothing here is a
> Product Owner acceptance.

---

## 1. What was asked, and why it mattered

Two defects were named in the P3-2 / A-6 work package:

1. **The published voice pack was never heard.** A pack could be uploaded, validated, approved and published,
   and the organisation's configuration saved — and the queue terminal still played the bundled
   `frontend/public/audio/manifest.json` catalogue, because no terminal-side consumer of a *published* pack
   existed. `QUE-006_W3_VOICE_CONFIGURATION_IMPLEMENTATION_AND_VERIFICATION_REPORT` states the state plainly:
   the configuration is "real but not audible".
2. **The account-free tracking page had no language control.** `pages/track/[token].js` read
   `window.sessionStorage.getItem('locale')` directly and offered no way to change it, so a patient who opened a
   slip's link was locked into whatever the browser had stored — or into Bangla by default — with no shell,
   no menu and no other route to a setting.

Both are frontend wiring defects. Neither is a new product behaviour, so neither required a product decision;
the permission consequence in §6.1 **does**, and it is raised rather than taken.

## 2. What the tree said before the first edit

The contracts were **read from the backend**, not assumed, because the whole module depends on them:

| Read | Fact established |
|---|---|
| `backend/organization/announcement_config.py:331–357` (`_organization_view`) | The org view returns `organization_id`, `organization`, `platform`, **`resolved`** (= `voice_pack_policy.resolve_config(platform, org_block, packs, org.id)`) and `available_packs`. `resolved` is the same precedence the runtime uses, so it is what is *in force*, not merely what is stored. |
| `backend/organization/announcement_config.py:360–370` | `GET /api/v1/orgs/{org_id}/announcement-config` is gated on **`org.read`**. |
| `backend/organization/voice_packs.py:361–379` | `GET /{pack_id}/manifest` (mounted under `/api/v1/voice-packs`) is gated on **`queue.view`**, reads through `_may_stream`, and returns `{id, language, version, status, manifest, manifest_checksum}` — **no `basePath`**, because organisation packs are not static files. A pack the caller may not stream answers a non-disclosing **404**. |
| `backend/organization/voice_packs.py` (`/assets/{asset_path:path}`) | The audio itself is served **authenticated**, from the same pack id, under `/api/v1/voice-packs/{id}/assets`. |
| `frontend/next.config.js` | `/api/v1/voice-packs/:path*`, `/api/v1/orgs/:path*` and `/api/v1/track/:path*` all have rewrites, so the browser origin reaches these routes. (`/track/:path*` deliberately has **none** — it is the page.) |
| `frontend/lib/auth.js:30–113` | `can(perm, user)`, `hasPermission`, `getUser`, `getToken`, `apiFetch` exist; `ROLE_PERMISSIONS` mirrors `backend/common/permissions.py`. |
| `frontend/lib/announcements/voice-packs.js:84–146` | `resolveAnnouncementConfig({ organizationId, organization, platform, packs, builtin })` — precedence organisation → platform → built-in → none, only `published` selectable, `builtin` keyed `{ bn, en }`. |
| `frontend/lib/announcements/prerecorded-audio.js:96–157, 280–355` | `createPrerecordedPlayer({ packProvider, audioFactory })` — `audioFactory(src)` is the seam, and `state.packId` already exists. |
| `frontend/styles/global.css:135–140` | `@media print { … .pqt-print-side button, nav, .dqds-lang { display:none !important; } }` — the existing `.dqds-lang` control style is **already** print-hidden. No new print rule was needed; reusing `.dqds-lang` inherits that guarantee. |

## 3. What was built

### 3.1 `frontend/lib/announcements/published-pack.js` (new — 15,101 B / 343 lines)

One module, no second configuration store, no second precedence rule, no second player.

| Export | What it does |
|---|---|
| `PACK_REASON` | The eight reasons a published pack is not used: `READY`, `NO_ORGANIZATION`, `NO_CONFIG_PERMISSION`, `CONFIG_UNREADABLE`, `NO_PUBLISHED_PACK`, `MANIFEST_UNREADABLE`, `ASSETS_UNAVAILABLE`, `PACK_TOO_LARGE`. |
| `MAX_PACK_CLIPS` = **60** | A pack larger than this is not prefetched onto a terminal. |
| `announcementConfigPath`, `packManifestPath`, `assetBasePath` | The three routes, built from a validated id (`/^[A-Za-z0-9][A-Za-z0-9._-]{0,119}$/`); an unusable id returns `''` so no request is built from it. |
| `packFromManifest(payload, source)` | `/manifest` answer → a player descriptor, with `basePath` = the authenticated asset route. Refuses anything that is not `{id, manifest.assets[]}`. |
| `packClipPaths(pack)` | Every playable clip as `{assetId, src, path}`; `src` from `joinBasePath` (the player's own rule) and `path` from `auditionPath` (the same validator the audition screen uses), so the cached key and the player's lookup cannot drift. Assets with no `playbackFile` are skipped; paths that would not survive re-validation are **reported**, never fetched. |
| `fetchPackClips({ pack, request, createObjectURL, revokeObjectURL, maxClips })` | Fetches each clip once and holds the bytes as `blob:` object URLs keyed by `src`. Refuses an empty pack, refuses an oversized pack **before downloading**, and on any failure releases what it did load and reports `ASSETS_UNAVAILABLE` — a half-loaded pack never reaches the player. |
| `createAssetAudioFactory(urlsOrGetter, createAudio)` | The `audioFactory` seam: maps a pack `src` onto its object URL and passes every other `src` (a built-in catalogue path) through unchanged, so one player serves both sources and is never rebuilt when the pack changes. A getter is accepted so a replaced map is read live. |
| `loadPublishedPack(options)` | The whole ladder: config read → `resolved` (the server's answer, used verbatim) → manifest → audio. **Every** refusal returns the built-in descriptor with a reason, so the terminal keeps working and never speaks a pack the selection rule rejects. |

**Server-authoritative selection.** `chosenPackId()` consumes `config.resolved.voice_packs[language]` and
`config.resolved.sources[language]` first. Only when an older server omits `resolved` does it apply the same
documented precedence rule locally, to the same inputs the server was given. The terminal therefore cannot
speak a pack the configuration screen does not show as in force.

**Authenticated audio, no token in a URL.** `readAssetBlob` issues its own `fetch` with the session bearer
header — `apiFetch` is JSON-only and cannot return bytes — and nothing is put in the query string. Object URLs
are `blob:` URLs, revoked on unmount **and** on pack replacement, so a long-lived queue display does not leak
one pack's audio per configuration change.

### 3.2 `frontend/components/queue/QueueAnnouncements.js` (14,060 B / 327 lines; +98 / −14)

The panel keeps exactly one player. On mount (when a session, a user and a built-in catalogue exist) it calls
`loadPublishedPack` with `can('org.read', user)` and `user.organization_id` — the client-side mirror of the
route's own permission, so a role that would be refused does not issue a request that can only 403. The result
feeds the *existing* pack provider; no second player, no second queue, no second cache.

- `language` (the panel's own announcement language) and `user.organization_id` are the only inputs.
- The pack's audio is fetched through the panel's bearer and held as `blob:` URLs; the map is passed to
  `createAssetAudioFactory` **through a closure** (`() => assetUrls`), so a pack change swaps the map without
  rebuilding the player.
- If the component unmounts while the pack is still loading, the freshly created object URLs are released
  immediately and nothing is installed — a late response cannot leak a catalogue.
- On unmount the installed release function runs and the map is dropped, so a queue display left open all day
  does not hold an old pack's audio.
- `data-testid="announce-pack"` now carries the pack actually in force (`state.packId`, so `platform.<lang>.draft.v1`
  until a published pack wins), and the operator sees which one it is (`announcePackInForce`, bn + en) — a
  terminal that silently falls back is a terminal nobody can diagnose.
- The panel adds no failure text for an unusable pack: it falls back to the built-in catalogue, which is the
  behaviour that existed before this change.
- The automatic `waiting → called` announcement path, the claim/outcome reporting and the duplicate policy are
  **untouched**.

### 3.3 `frontend/pages/track/[token].js` (7,928 B / 197 lines; +37 / −7)

The account-free page gained a real control, present on all three of its states (error, loading, loaded):

- `readLocale()` replaces the direct `sessionStorage` read: it delegates to the shared `getLocale()` from
  `lib/i18n.js`, so the page and the authenticated shell agree on the key and the default (a value that is not
  `en` is treated as `bn`, which is what `tIn` falls back to anyway).
- `toggleLanguage()` calls the shared `setLocale()`, so the choice **persists** in `sessionStorage` exactly like
  every other page, and a reload or a second visit keeps it. No new storage key, no new cookie, no server call;
  if storage is unavailable (private mode) the switch still holds for the current view.
- The button is `className="dqds-lang"` with `data-testid="pqt-lang"`, `aria-label` from
  `pqtLangSwitchLabel` — the same control language the rest of the product uses, which is also why it is
  already hidden by the print rule in §2. On the loaded card it sits in the `.pqt-head` row beside the title;
  on the error and loading states it sits directly in the card, so a patient is never stuck in the wrong
  language while waiting for data.
- The page is still account-free: it sends no bearer, reads only its own token route, and the control is
  client-side only.

### 3.4 `frontend/lib/i18n.js` (+4) and `frontend/styles/global.css` (+4)

Three strings in both languages — `announcePackInForce`, `pqtLangSwitch`, `pqtLangSwitchLabel` — and one CSS
rule, `.pqt-head`, which lets the title row hold the button without wrapping at 360 px. No existing key, value
or rule was changed.

## 4. What happens when the published pack cannot be used

Every row below was exercised by a test (§5.2). "Built-in" means the bundled `public/audio/manifest.json`
catalogue, i.e. the pre-existing behaviour; the terminal never goes silent and never guesses.

| Reason | When | What the terminal does |
|---|---|---|
| `READY` | config read, manifest and every clip all succeeded | speaks the **published** pack; the operator sees its id |
| `NO_ORGANIZATION` | no session, or the user carries no `organization.id` | built-in |
| `NO_CONFIG_PERMISSION` | the role does not hold `org.read` (see **§6.1**) | built-in, **no request issued** |
| `CONFIG_UNREADABLE` | the configuration route refused or answered something unparseable | built-in |
| `NO_PUBLISHED_PACK` | nothing is in force for this language (all `builtin`/`null`) | built-in |
| `MANIFEST_UNREADABLE` | the pack's `/manifest` answered 404/error/unparseable | built-in |
| `ASSETS_UNAVAILABLE` | one clip of the pack could not be fetched or decoded into a blob | built-in; **every** object URL already created is revoked first |
| `PACK_TOO_LARGE` | the pack declares more than `MAX_PACK_CLIPS` (60) playable clips | built-in, refused **before** the first download |

The catalogue's real size is 28 assets / 56 manifest references, so 60 is headroom for a modest custom pack,
not a limit reached by the shipped set.

## 5. Tests

### 5.1 A new module with its own suite

`frontend/tests/queue-announcement-published-pack.test.mjs` (new — 21,924 B / 477 lines, **22 tests**, no
production import of React, no network, no audio):

| § | Covers |
|---|---|
| 1 | route construction and id validation — a hostile or empty id builds **no** path |
| 2 | `packFromManifest` — accepts the real `/manifest` shape, refuses every other shape |
| 3 | `packClipPaths` — `src` comes from the player's `joinBasePath`, unplayable assets are skipped, unsafe paths are reported and never fetched |
| 4 | `fetchPackClips` — one fetch per clip, object URLs keyed by `src`, empty/oversized packs refused before download, a mid-pack failure releases everything already loaded |
| 5 | `createAssetAudioFactory` — pack `src` → object URL, built-in catalogue path passed through unchanged, getter form read live |
| 6 | `loadPublishedPack` — **all eight** `PACK_REASON` outcomes, the caller's bearer used (and only the caller's), and the built-in descriptor returned with the reason on every refusal |

### 5.2 The W3 seam was rewritten, not weakened

`tests/queue-announcement-voice-packs.test.mjs` (+6 / −1) previously asserted the *old* shape of the panel's
call. It now asserts what the panel actually passes: the published descriptor with the server's `resolved`
selection, and — separately — that a bare built-in pack is still accepted, so the fallback path keeps its
coverage.

### 5.3 Existing protection is intact

`i18n-coverage` (every visible string has both languages) passes with the three new keys, and
`queue-announcement-prerecorded`, `queue-announcement-controller`, `queue-announcements-boundary`,
`queue-announcement-voice-packs` and `queue-announcement-w2-integration` all pass unchanged — the player and the
W2 queue path were not modified.

## 6. Executed evidence

Run on the Windows workstation, 2026-12-07, from `frontend/`, against this working tree.

| Command | Result |
|---|---|
| `node --test tests/queue-announcement-published-pack.test.mjs` | **22 tests · 22 pass · 0 fail** |
| the seven announcement/i18n modules together (`published-pack`, `voice-packs`, `w2-integration`, `queue-announcements-boundary`, `i18n-coverage`, `prerecorded`, `controller`) | **95 tests · 94 pass · 0 fail · 1 skipped** — the skip is the pre-existing `next/dist/build/swc unavailable in this install` JSX-compile check, identical before this change |
| `npm test` (whole tree) | **963 tests · 961 pass · 0 fail · 0 cancelled · 2 skipped**, `exit=0` |
| `npx next build` | **exit 0**; `/queue` 21.5 kB (178 kB first load), `/track/[token]` 1.67 kB (120 kB first load) |

Not a single pre-existing test changed its verdict, and no test was deleted, skipped or loosened to reach these
numbers.

### 6.1 A finding this work package surfaced, raised and not taken

`GET /api/v1/orgs/{org_id}/announcement-config` requires **`org.read`**
(`backend/organization/announcement_config.py:363`), and `org.read` is held only by `super_admin` and
`org_admin` (`backend/common/permissions.py:42,54`; mirrored in `frontend/lib/auth.js:34,43`).
`branch_admin` and **`receptionist`** — the two roles that actually operate the queue desk — hold `queue.*` but
**not** `org.read`. The pack **audio** route needs only `queue.view`, so a receptionist can stream a pack; the
only route that says *which* pack is in force is the one they may not read.

Therefore, as built and as tested:

- `super_admin` / `org_admin` sessions on `/queue` speak the **published** pack;
- `branch_admin` / `receptionist` / `doctor` sessions fall back to the **built-in** catalogue, correctly and
  silently (`PACK_REASON.NO_CONFIG_PERMISSION`), with no request issued and no error shown.

This is a permission design decision, not a defect in the wiring: the terminal must not be given a
configuration read the server refuses, and it must not be given a second, weaker route invented on my own
authority. **Three options are open to the Product Owner (§9, O-P3A6-1).** Nothing was changed in
`backend/common/permissions.py`, in the route's `require_permission`, or in `ROLE_PERMISSIONS`.

## 7. Grade against `.clinerules` §7

| Level | Verdict | Why |
|---|---|---|
| IMPLEMENTED | **yes** | the module exists, is imported by the panel and by the page, and is reachable from the running build |
| TESTED | **yes** | 22 new tests, 95 focused, 963 whole-tree, all green, plus a compiling production build |
| VERIFIED | **no** | no browser run, no authenticated session, no published pack on the host, no audio heard, no device. Nothing in this report rests on a second independent artefact |
| ACCEPTED | **no** | not submitted for acceptance; §6.1 is an open decision |

## 8. Governance and skill compliance (`.clinerules` §6)

- **Applicable governance documents:** `docs/governance/AMSDP_Engineering_Governance_Assessment.md` §3
  (adapted agent-rules), `docs/product/AMSDP_Business_Rules_V1.0.md` (announcement and tenant rules),
  `docs/governance/AMSDP_Docs_Index_V1.0.md` (read first, per §12), and the QUE-006 W3 / MP-33 records cited in
  §2. Frontend row of the §4 routing table: `saas-frontend-ux.md` as adapted — honoured by reusing the existing
  components, the existing player and the existing language-control pattern rather than introducing new ones.
- **Skills:** **none installed** in this workspace (§5). No skill was used, and none is claimed. The report
  therefore says plainly: governance documents only.
- **Non-negotiables (§3) checked:** no secret, token or credential is logged, written or displayed; the pack id
  is not a secret and no audio URL carries a token; authorisation remains server-side and unchanged; the tenant
  column is still only `organization_id`; the audit trail was not touched; no schema change, therefore no
  migration; nothing was claimed that was not run.
- **Execution boundaries (§9):** edits were confined to `frontend/`; no server, database or Docker command was
  run; no destructive Git command was used.
- **Documentation (§11/§12):** this report is written under `docs/implementation/`, is registered in
  `docs/governance/AMSDP_Docs_Index_V1.0.md` (Revision 151), and the work package is recorded in
  `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` (§104).

## 9. What was not done, and the open items

**Not done, deliberately:** no backend change; no migration or schema edit; no seed; no audit write; no
deployment; no database read or write of any kind; no change to any permission matrix; no new dependency
(`package.json` untouched); no change to the player, the W2 claim/report path, or the announcement wording; no
removal or renaming of any audio asset.

| ID | Open item | Why it matters | Owner action |
|---|---|---|---|
| **O-P3A6-1** | The published pack is only heard by `super_admin` / `org_admin`, because the configuration read needs `org.read` and the desk roles do not hold it (§6.1). | Until it is decided, the feature is correct but inert for the reception desk — the role the queue panel exists for. | Choose one: **(a)** allow `org.read` on the GET for `queue.view` holders; **(b)** add a narrow `queue.view`-gated read-only "which pack is in force" route returning only `resolved`; **(c)** accept the current behaviour and document that only administrative sessions hear a published pack. (a) and (b) are backend changes and need approval before they are written. |
| **O-P3A6-2** | No browser, no authenticated session, no published pack, no audio. | Everything here is unit-tested logic plus a compiling build; the audible behaviour is unproven. | VERIFIED requires a real session on `/queue` with a published pack, and a listening check. |
| **O-P3A6-3** | `MAX_PACK_CLIPS` = 60, and the whole pack is prefetched eagerly on mount. | A larger pack is refused wholesale (falls back to built-in), and a big pack costs bandwidth on the terminal before the first announcement. | Decide whether the cap should rise, and whether fetching should be lazy per segment instead of eager. |
| **O-P3A6-4** | The operator sees the pack **id** (`announcePackInForce`). | It is an internal identifier, not PII, but it is new text on an operator screen. | Confirm the wording/visibility, or ask for it to be hidden outside diagnostics. |
| **O-P3A6-5** | Deployment. | §15 authorises a routine deployment of published, tested code; this tree is not yet published. | Deploy after the commits in §10 are pushed, and re-check `PACK_REASON` on the host. |

## 10. Publication

Published under `.clinerules` §14 in **import-closed layers**, because the module, the panel, the page, the
i18n keys, the CSS and the test that reads them form one unit: a partial commit would not import.

1. `frontend/` code, tests and styles — the work package itself.
2. This report, the work-package register entry and the Documentation Index registration.
3. Any correction these two commits require (the register cannot cite its own SHA).

Every commit is expected to contain only the named files; the working tree also carries the Product Owner's own
uncommitted public-website material, which was **not** staged, **not** modified and **not** reverted. SHA values,
the remote verification and the file lists are recorded in the register (`§104`) and the Index (`Revision 151`).
