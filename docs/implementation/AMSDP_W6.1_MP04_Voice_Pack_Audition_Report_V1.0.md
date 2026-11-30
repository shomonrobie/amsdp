# AMSDP — W6.1 / MP-04 Voice Packs: audition, and the gap that made it a label

**Milestone:** W6.1 (MP-04 voice packs; queue calling) · **Business Rules Parts:** §8 (facility configuration), §43 (no invented clinical scoring), §51 (auditability)
**Status:** **IMPLEMENTED + TESTED (frontend rules + source contract + production build); audibility NOT VERIFIED, NOT ACCEPTED**
**Date:** 2026-11-29 · **Version:** 1.0

> Evidence standard (`.clinerules` §7). IMPLEMENTED: the code exists and is
> reachable. TESTED: the named tests pass in this tree. **Not** VERIFIED: no
> browser session, no listening test, no live API call — the backend suites that
> would exercise the asset route end to end are **BLOCKED (B-5)**, PostgreSQL
> `127.0.0.1:5433` refusing connections. **Not** ACCEPTED: unsigned by the Product
> Owner.
>
> **The one claim this report refuses to make:** that an announcement is audible.
> A clip that decoded in a test browser proves the bytes are playable. It proves
> nothing about a waiting-room speaker, and no automated test can.

---

## 1. What was inspected first, and what already worked

MP-04 was reported complete before this window. It was not — but almost all of it
was. The lifecycle below was **verified to exist and is unchanged**; nothing was
rewritten to make room for this window.

| Operation | Where it already lives | State |
|---|---|---|
| Upload + validation | `POST /api/v1/voice-packs` → `policy.validate_pack_upload` | **Works.** Everything is validated before a byte is written; a failure returns `422 {message, problems[]}` — itemised, not one fault per attempt |
| Validate / submit / approve / reject / publish / retire | `policy.transition` via `_run_transition`, one `AUDIT_ACTION` per step | **Works.** Approval is `platform.admin` alone, so an organisation can never mark its own pack human-reviewed |
| Versioning | unique `(organization_id, language, voice_name, version)`, `policy.next_version`, `409` on overwrite | **Works.** A published version is never overwritten; new content is a new row |
| Platform / organisation scope | `_visible`, `_may_stream`, `policy.resolve_scope`, `resolve_pack_access` | **Works.** A foreign or withheld pack is a non-disclosing `404` |
| Bangla + English | `language` column, `policy.DEFAULT_LANGUAGE = "bn"`, shipped `/audio/manifest.json`, `lib/announcements/content.js` | **Works.** Approved wording with the token-serial pronunciation rule |
| Queue call → announcement | `PATCH /api/v1/queue/{id}` `{"action":"call"}`; `lib/queue/queue-call.js`; `queuing/events.py` `call_event_id`; `POST /api/v1/queue/{entry_id}/announcement` claim | **Works.** The entry id comes from the row, the event id from the server, and the claim is per entry — a stale or foreign event is refused `409`/`404` |

## 2. The genuine gap: "Audition" opened a description

`GET /api/v1/voice-packs/{id}/preview` returns a **descriptor** — metadata, the
manifest, the validation problems, and whether the pack is selectable. It returns
no sound. The screen's button was already labelled *Audition*
(`vpPreview: 'Audition'`), and what it opened could only describe a pack.

That is a real defect in a review workflow: **a reviewer cannot approve a voice
they have not heard**, and MP-04's lifecycle puts the approval before publication
for exactly that reason.

## 3. The technical finding that shaped the fix

`GET /api/v1/voice-packs/{id}/assets/{asset_path:path}` is authenticated by
`get_current_user` — a **Bearer token in a header**. An `<audio src="…">` element
cannot send that header, so the obvious implementation (point the element at the
route) is answered `401` every time. Two further facts made the fix small:

* `policy.pack_descriptor` already publishes `basePath` =
  `/api/v1/voice-packs/{id}/assets` and the asset list, and its docstring says
  `normalisePack` in `segments.js` reads exactly those keys;
* the asset route already re-validates every segment on the way out and refuses a
  path the manifest does not declare (`404`, no listing, no filesystem path).

So the bytes are **fetched with the caller's own credential** and handed to the
media element as an object URL, revoked as soon as the clip ends. No new route, no
public URL, no shareable link, and the existing server-side authorisation is
unchanged.

## 4. What was built

Two new files, one wiring change, one i18n block, one test suite. **No backend
change** — the route, the permission and the path validation were already right.

**`frontend/lib/voice-pack-audition.js` (`13 199 B / 382 lines`)** — the rules,
pure and dependency-free:

* `auditionPath(basePath, playbackFile)` — builds one asset path and returns `''`
  for anything the server would not serve: a base that is not
  `/api/v1/voice-packs/…`, any `..`, a backslash, whitespace, an absolute file, a
  segment that fails `SEGMENT_RE`. Every segment is then percent-encoded. The test
  suite asserts `SEGMENT_RE.source` is **byte-identical** to
  `voice_pack_policy.SAFE_SEGMENT_RE`, so the mirror cannot drift;
* `auditionClips(descriptor)` — manifest order, de-duplicated by `playbackFile`,
  non-audio assets skipped silently (a digits table is not a clip), an unsafe path
  **reported** as `refused`, and the list bounded at `MAX_AUDITION_CLIPS = 60`
  with the excess reported rather than dropped;
* `createAuditionController({request, createObjectURL, revokeObjectURL,
  audioFactory, onState})` — one clip at a time, `BUSY` for a second press, the
  object URL revoked on *every* exit path (ended, error, stop, dispose), a browser
  autoplay refusal reported as `AUDIO_UNAVAILABLE` instead of a silent success,
  and `403`/`404` distinguished from a media error.

Nothing in that module fetches, opens a socket or touches `window`: `request` is
injected, so the whole state machine is testable in `node --test`.

**`frontend/components/voice-packs/PackAudition.js` (`6 663 B / 167 lines`)** — the
panel. It creates the controller **after mount** (`URL.createObjectURL` does not
exist on the server and the page is server-rendered), loads the descriptor the
preview already returned, renders one Play per clip with a per-clip status, lists
refused clips with their reason, and states in both languages that a successful
clip proves playback *here* — not that a facility's speakers are audible.

`createAssetRequest()` reads `getToken()` at call time and sends
`Authorization: Bearer …`, exactly as `apiFetch` does. `apiFetch` itself cannot be
reused: it parses JSON unconditionally and an audio asset is bytes.

**`frontend/pages/voice-packs.js`** — one import and three lines: the panel renders
inside the existing `PackDetail` whenever `preview.descriptor` is present, so it is
reachable only after a real, authorised preview.

**`frontend/lib/i18n.js`** — 14 keys in **both** `bn` and `en`
(`vpAudition*`). Bangla is the first language of the product, not a translation
pass over English strings, and the "not proof of audibility" sentence was written
in Bangla rather than left carrying an English adjective in the middle.

## 5. Tests and results

`frontend/tests/voice-pack-audition.test.mjs` (`15 095 B / 372 lines`) —
**25 tests, 25 passed** (`var/w61_audition_tests.txt`):

* path construction against the route the router actually declares
  (`/assets/{asset_path:path}`), and refusal of `..`, absolute paths, backslashes,
  an embedded space, a dot-leading segment, a wrong base, a `//` host, and the bare
  `/api/v1/voice-packs`;
* `SEGMENT_RE` parity with `voice_pack_policy.py`, read from source;
* clip selection: order, de-duplication, non-audio skipped, unsafe reported, the
  60-clip bound, and an empty descriptor;
* the controller: a clip plays through the authenticated path and its URL is
  revoked at `ended`; unknown clip `NO_CLIP` before any fetch; no `request` →
  `NO_REQUEST`, nothing created; `403` → `FORBIDDEN` **and no object URL**; `404` →
  `NOT_FOUND`; media `error` → `MEDIA_ERROR` + revoke; autoplay rejection →
  `AUDIO_UNAVAILABLE`; a second clip is `BUSY` with exactly one request; **stop
  during the fetch cancels it** (nothing created, later resolution ignored); stop
  mid-clip pauses and revokes; dispose refuses further playback;
* the screen and the words: the page imports and renders the panel, the panel uses
  `getToken()` and never `apiFetch` for audio, the route is
  `queue.view`-guarded and returns `FileResponse`, and every refusal code has a
  sentence in both languages.

**Whole frontend suite:** `674 tests / 672 passed / 0 failed / 2 skipped`
(`var/w61_frontend_suite.txt`) — up from `649 / 647 / 0 / 2`, exactly +25.
**Build:** `npm run build` → **Compiled successfully**, `/voice-packs` **10.2 kB /
132 kB** (`var/w61_build.txt`).
**Backend, unchanged:** `test_voice_pack_policy.py` **50 passed in 0.13 s**.

## 6. What this window does **not** claim

1. **Audibility.** No browser session ran, no operator listened. A human listening
   test on the queue terminal remains **PENDING** (O-W6.1-1). Every prior
   announcement report says the same, and this one does not quietly change that.
2. **The asset route end to end.** `test_voice_packs_api.py` needs PostgreSQL and
   is **BLOCKED (B-5)**. The panel's path contract is asserted against the router
   source, not against a served byte.
3. **An upload screen.** The backend accepts a complete pack version (manifest +
   base64 assets) and validates it item by item; the browser has **no** upload
   form. That is a product decision about who authors packs and where the audio
   comes from, not a missing control to be improvised (O-W6.1-2).
4. **The terminal speaking the configured pack.** This is the most important
   finding of the window, and it is deliberately **not** fixed here.

### 6.1 The terminal does not read the published pack

`components/queue/QueueAnnouncements.js` loads `/audio/manifest.json` — the
**bundled** catalogue — and wraps it as a `builtin` pack:

```js
const builtin = { [language]: { id: 'platform.' + language + '.draft.v1', … } };
const resolved = resolveAnnouncementConfig({ builtin });   // no organization, no platform, no packs
```

The precedence resolver is complete and tested (`lib/announcements/voice-packs.js`),
`GET /api/v1/orgs/{org_id}/announcement-config`, `GET /api/v1/platform/announcement-config`
and `GET /api/v1/voice-packs` all exist, and the admin screen can publish, release
and select a pack. **But the queue terminal never asks any of them**, so a facility
that selects a pack changes nothing audible; the shipped draft is what plays.

The file says so itself — *"The facility language setting (OD-2) does not exist
yet"* — and that comment is now out of date: the setting exists. The reason this
was not wired in this window is not laziness, it is the same technical constraint
as §3 plus a product choice:

* the assets are Bearer-authenticated, so terminal playback needs the same
  fetch→object-URL path, i.e. prefetching every clip on page load;
* choosing between *prefetch all clips*, *fetch per call*, and a *signed URL* is an
  architecture decision with real cost on a 4 GB-VRAM demo host;
* and whatever is chosen changes the **live** announcement path, which can only be
  verified by a listening test this environment cannot perform.

So it is raised, precisely, as **O-W6.1-3** with the two candidate designs, rather
than half-wired and declared done.

## 7. Open items

| Item | Question this report cannot answer | Why it is not decided here |
|---|---|---|
| **O-W6.1-1** | Does an announcement actually play on the facility's terminal and speaker? | Needs a browser, an operator and a room. Recorded PENDING, never assumed |
| **O-W6.1-2** | Is there a browser upload/authoring screen for voice packs? | Backend is complete; authoring is a product decision (who may upload, from where) |
| **O-W6.1-3** | Which pack should the terminal speak: the bundled catalogue, or the published/configured one — and by which transport? | Requires the prefetch-vs-per-call-vs-signed-URL decision above; the resolver and all three endpoints already exist |
| **O-W6.1-4** | Should a clip's `required` flag gate audition (only required clips listed)? | The panel lists every audio asset so a reviewer hears what the pack contains; changing that is a review-workflow choice |

## 8. Governance and Skill Compliance

**Applicable governance, per `.clinerules` §4 (frontend UI row and backend API
row):** `saas-frontend-ux.md` (as adapted in Assessment §3), the AMSDP UI/UX
assessment, shared components (`frontend/components/`), `frontend/lib/i18n.js`,
`saas-application-security.md` (adapted) for the authenticated asset route, and
Business Rules §8/§43/§51. **Installed skills: NONE** (§5) — no skill package exists
in this workspace, so the governance documents above were used and no skill usage is
claimed.

**Evidence that the instructions were followed.**

* §3 non-negotiables: no secret, token or credential is logged or exposed (the
  panel sends the caller's own header and never prints it); the interface is not
  the boundary (the asset route keeps `queue.view`); foreign packs stay `404`; no
  audit trail is rewritten (this window writes **no** audit event — it is read-only).
* §11: the report is written under `docs/implementation/`, filename
  `AMSDP_<Topic>_<Version>.md`; nothing was migrated, so no manifest entry applies.
* §12: `docs/governance/AMSDP_Docs_Index_V1.0.md` was read first; the QUE-006 / MP-04
  documents it maps were used (`live-demo-frontend-announcement`), and every path
  cited here was opened in this session.
* §7: the status is stated identically everywhere — **IMPLEMENTED + TESTED
  (frontend rules + source contract + build), NOT VERIFIED, NOT ACCEPTED**.
* §9: no server was started, no test suite was run against a live stack, nothing was
  committed or pushed, and the Ubuntu demo database was not touched.

**Tests actually run:** `voice-pack-audition.test.mjs` 25/25; frontend suite
674/672/0/2; `npm run build` compiled; `test_voice_pack_policy.py` 50/50.
**Deviations:** none. **Skills unavailable:** all (§5). **Unresolved:** O-W6.1-1…4,
and B-5 keeps the route-level half unproven.

**Documents added:** this report (Docs Index Revision 78).


