# AMSDP — W6.2 / MP-47 Voice-Pack Management: the version history nobody could see

**Milestone:** W6.2 (MP-47 voice-pack management improvements) · **Business Rules Parts:** §8, §51
**Status:** **IMPLEMENTED + TESTED (frontend rules + source contract + production build); route UNVERIFIED, NOT ACCEPTED**
**Date:** 2026-11-29 · **Version:** 1.0

> Evidence standard (`.clinerules` §7). The presentation rules and the route
> contract are **TESTED**; the route itself has **not** been called with a session,
> because the API tests that would do so are **BLOCKED (B-5)** (PostgreSQL
> `127.0.0.1:5433`, connection refused). **Not** VERIFIED, **not** ACCEPTED.

---

## 1. What MP-47 asked for, and what was already there

MP-47 is *voice-pack management improvements*, with the instruction not to duplicate
MP-04. The inspection (§W6.1 §1) found most of the management surface complete:
upload with itemised validation, the full `validate → submit → approve → reject →
publish → retire` lifecycle with an audit event per step, platform availability,
and `draft → published → retired` immutability.

One thing was conspicuously missing, and it is the thing MP-47 names:

**`policy.versions_of` existed, was unit-tested, and no code consumed it.**

```
backend/organization/voice_pack_policy.py:426   def versions_of(...)   ← definition
                                             (no other file references it)
```

(Verified by searching `backend/organization` for the name: the only hits are the
`def` line and its own recursive reference in the docstring — no call site anywhere
in the service.)

Consequences, all of them real:

* the library **listed** versions (they are separate rows) but never said they were
  versions *of the same voice*, so an operator saw `v1 published` and `v2 draft` as
  two unrelated packs;
* the fact a **rollback depends on** — that an earlier published version still
  exists beneath the current one — was invisible on screen;
* no screen showed the number the next upload would receive, so a re-upload was a
  guess that could collide (`409 version number is already used`).

`policy.rollback_target` *was* consumed, by the announcement-config rollback route,
so the rollback could restore a version the operator could not see. That is the
shape of the defect: the mechanism was implemented, the visibility was not.

## 2. What was built

**Backend — one read-only route**, `GET /api/v1/voice-packs/{pack_id}/versions`
(`voice_packs.py`, now `34 376 B / 772 lines`):

* the family is `(organization_id, language, voice_name)` — the **exact tuple the
  unique constraint already uses**, so the history is the same set of rows a new
  upload is numbered against, not a second notion of "family";
* `_visible_or_404` first, so a pack this caller may not see answers `404` and its
  family is never disclosed; the capability is `org.read`, the same one the library
  list and the preview already require — **no new capability, no matrix edit**;
* `policy.versions_of` produces the order and `policy.next_version` the next free
  number; each row's `selectable` comes from `policy.check_selectable` for *this*
  caller's organisation, so the screen cannot claim a foreign or withheld pack is
  usable;
* **read-only by construction:** no `session.commit`, no audit event, no state
  change — the same contract as `/preview`. The test suite asserts the absence of
  `record_audit` / `record_platform_audit` / `commit` from that function's source.

**Frontend — a pure helper and a panel:**

* `versionRows(history, selectedId)` in `lib/voice-pack-admin.js` (now
  `15 366 B / 398 lines`) — orders newest-first, filters rows without a numeric
  version, and takes `current` / `selectable` / `published` **from the server
  payload**. Its one fallback is stated in the code: an older server that has no
  `current` key falls back to the id the page selected, so no version is ever
  rendered as "current" by default;
* `VersionList` in `pages/voice-packs.js` (now `25 878 B / 637 lines`) — renders
  `v{n}`, the status label, a *Shown here* marker and a *Selectable* marker, with
  the next version number in the header;
* `openPreview` now performs a **second, independent read** for the history. Its
  failure sets `history` to `null` and is deliberately **not** written over the
  page's error line: a history that cannot be read must not hide the pack itself;
* 4 keys in both `bn` and `en`.

## 3. Tests and results

`frontend/tests/voice-pack-versions.test.mjs` (`6 584 B / 165 lines`) —
**12 tests, 12 passed** (`var/w62_versions_tests.txt`):

* newest-first ordering even when the server's array is reversed; `current`,
  `published` and `selectable` taken from flags and not recomputed; the documented
  fallback for a payload without `current`; `next` from the server with the
  `latest + 1` fallback; `published` counted from statuses; rows without a numeric
  version ignored rather than rendered blank;
* the route contract, read from source: `org.read`, `_visible_or_404`, the three
  `policy.*` calls, the family tuple, the unique constraint it mirrors, **no audit
  write and no commit**, and declaration before the sibling `/{pack_id}/…` routes;
* the policy still sorts `reverse=True` (the assumption the screen is built on);
* the page fetches `/versions` and renders `VersionList`, and all four sentences
  exist in both languages.

**Whole frontend suite:** `686 tests / 684 passed / 0 failed / 2 skipped`
(`var/w62_frontend_suite.txt`) — from `674 / 672 / 0 / 2`, exactly +12.
**Build:** **Compiled successfully**, `/voice-packs` **10.6 kB / 133 kB**

## 4. What this window does not claim

* **The route has never been called with a session.** `test_voice_packs_api.py`
  needs PostgreSQL (B-5); the contract is asserted against source. Nothing here is
  VERIFIED.
* **No upload screen.** MP-47's "upload mechanism" is reused, not rebuilt: there is
  still no browser form (O-W6.1-2). The history now tells an uploader which number
  to use, which is the part a form would need.
* **No rollback control on this screen.** The rollback route exists
  (`POST /orgs/{id}/announcement-config/rollback`) and the history now shows what it
  would restore, but offering a button here would duplicate a control the
  configuration tab already owns. Left as a decision (**O-W6.2-1**), not added.
* **Retired versions are shown, not hidden.** A retired row stays in the history
  because the row is never deleted; `status` says `retired`, and no version is
  presented as usable unless the server says `selectable`.

## 5. Open items

| Item | Question | Why it is open |
|---|---|---|
| **O-W6.2-1** | Should the library screen also offer *roll back to this version*, or is the configuration tab its only home? | Two entry points to one audited route is a UI decision, not a gap |
| **O-W6.2-2** | Should a **rejected** version be re-submittable, or must a rejection force a new version row? | `policy.transition` decides today; the screen shows the refusal rather than proposing a new rule |
| **O-W6.2-3** | Does the operator need a *diff* between two versions (which clips changed)? | The manifest and checksum support it; nothing in the approved rules asks for it |

## 6. Governance and Skill Compliance

**Applicable governance (`.clinerules` §4):** the backend API row
(`saas-application-security.md`, adapted; Business Rules §8/§51) and the frontend UI
row (`saas-frontend-ux.md` adapted, shared components, `frontend/lib/i18n.js`), plus
the multi-tenant row (`saas-multitenant-data.md` adapted) for the family tuple.
**Installed skills: NONE** (§5); no skill usage is claimed.

**Evidence of compliance.**

* §3: the tenant key is still `organization_id`; a foreign pack answers `404`, not
  `403`; no audit trail is written by a read; no secret is exposed; the interface is
  not the boundary — `org.read` is enforced on the route whatever the screen renders.
* §7: the status line is identical in the report, the register and the programme:
  **IMPLEMENTED + TESTED (contract/build), NOT VERIFIED, NOT ACCEPTED**.
* §11: written under `docs/implementation/` with the `AMSDP_<Topic>_<Version>.md`
  convention; no migration, so no manifest entry.
* §12: the Docs Index was read first; every path cited here was opened in this
  session.
* §9: nothing was started, deployed, committed or pushed; no demo database touched.

**Tests actually run:** `voice-pack-versions.test.mjs` 12/12; frontend suite
686/684/0/2; `npm run build` compiled. **Deviations:** none. **Unresolved:** O-W6.2-1…3
and B-5.

**Documents added:** this report (Docs Index Revision 78).

(`var/w62_build.txt`).
