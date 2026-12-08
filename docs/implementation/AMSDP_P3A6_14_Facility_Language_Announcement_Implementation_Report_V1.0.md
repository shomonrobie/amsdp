# AMSDP — O-P3A6-14 Implementation Report: the announcement language follows the facility, not the operator's UI locale

> **Task ID:** `AMSDP-O-P3A6-14-2026-12-07`
> **Finding:** **O-P3A6-14** — opened in `docs/implementation/AMSDP_P3A6_12_Published_Organisation_Voice_Pack_Readiness_Assessment_V1.0.md`
> (twelve-item defect register, second blocking defect) and restated as *"terminal locale"* in
> `docs/deployment/AMSDP_O_P3A6_13_Voice_Pack_Storage_Assessment_and_Infrastructure_Approval_Request_V1.0.md` §15.3.
> **Date:** 2026-12-07 · **Branch:** `hackathon-mvp` · **Workstation HEAD at package start:** `e316dff049917717cb8fca31aae3f11779a70b5`
> **Grade (`.clinerules` §7):** **IMPLEMENTED · TESTED** — **NOT VERIFIED live · NOT ACCEPTED**
> **Written to:** `docs/implementation/` (`.clinerules` §11). No document was moved, renamed or deleted, so
> **no migration-manifest entry is due** (§11). Docs Index: **Revision 157**.

---

## 1. The defect, stated exactly

The queue terminal chose what language to announce in from the **browser's interface locale**:

```js
// frontend/components/queue/QueueAnnouncements.js, before this package
// The facility language setting (OD-2) does not exist yet, so the client
// speaks the operator's current interface language and never guesses.
const language = getLocale() === 'en' ? 'en' : 'bn';
```

Meanwhile the server had already answered the authoritative value. `GET /api/v1/orgs/{org_id}/announcement-pack`
returns `{language, voice_packs, sources, warnings}`, where `language` is produced by
`backend/organization/voice_pack_policy.py:resolve_config` — organisation block → platform block →
`DEFAULT_LANGUAGE`, each value accepted only if it is in `LANGUAGES = ("bn", "en")`
(`voice_pack_policy.py:82-83`). The panel **ignored that field entirely**.

Two consequences, both real and both reachable in the demo as configured:

1. **A Bangla-configured facility with an English-UI browser spoke English.** The facility's own
   configuration had no effect on what patients heard.
2. **It was worse than a wrong voice — it produced the wrong *pack*.** For a facility that has published
   only a Bangla pack, the server answers `voice_packs: {bn: "vp-…", en: null}`. Asking for `en` yields
   `chosenPackId → null` → `NO_PUBLISHED_PACK` → the built-in **English** catalogue. A published Bangla
   pack could be uploaded, approved, published, selected — and never heard, on every English-UI terminal,
   with no diagnostic that said why.

This is a *language-policy* defect, not a cosmetic one: the interface locale of a receptionist decided
the language a facility speaks to its patients.

## 2. The authoritative source, read rather than assumed

| Step | Where | What it establishes |
|---|---|---|
| precedence rule | `backend/organization/voice_pack_policy.py:resolve_config` — `LANGUAGES` `:82`, `DEFAULT_LANGUAGE = "bn"` `:83` | the facility language is resolved **server-side**, per language, organisation → platform → default |
| projection | `backend/organization/announcement_config.py:406-426` `resolved_pack_selection` | the terminal receives `PACK_SELECTION_FIELDS = ("language", "voice_packs", "sources", "warnings")` (`:403`) — the server's own answer, narrowed |
| route | `announcement_config.py:429-464` `get_organization_pack_selection` | gated on `PACK_SELECTION_CAPABILITY = "queue.view"` (`:396`); tenant from the token via `_scoped_org` (foreign tenant ⇒ non-disclosing **404**); `_visible_pack_rows` is the same visibility the configuration screen uses; **read-only, un-audited** (no request body, so no client-supplied language exists to trust) |
| configuration surface | `announcement_config.py:467-502` | the language is *set* through `PUT …/announcement-config` (`org.manage`), which is a business-data change and is **not** part of this package (§13.5) |

**Conclusion drawn from the code, not from convention:** the facility language is a server fact. The
client may hold a *default* until that fact arrives; it may never hold the *decision*. There was no
ambiguity requiring a Product Owner ruling — the policy already existed, was documented, and was being
ignored by its own consumer.

## 3. What was implemented

Two files, one seam, no API change, no migration, no configuration change.

### 3.1 `frontend/lib/announcements/published-pack.js`

* **`announcementLanguage(value)`** (new, exported) — returns `'bn'`, `'en'` or `''`. Exactly the set
  `voice_pack_policy.LANGUAGES` declares; `'BN'`, `'en-US'`, `'fr'`, `null`, `''` are all rejected
  rather than coerced. It is the only check the terminal applies to the server's answer.
* **`DEFAULT_ANNOUNCEMENT_LANGUAGE = 'bn'`** (new, exported) — mirrors `voice_pack_policy.DEFAULT_LANGUAGE`
  so the pre-read default and the server default cannot drift silently.
* **`loadPublishedPack`** now treats `options.language` as a **pre-read default** and adopts
  `selection.language` the moment the server answers:

  ```js
  const requested = announcementLanguage(options.language) || DEFAULT_ANNOUNCEMENT_LANGUAGE;
  let language = requested;
  …
  language = announcementLanguage(selection.language) || language;   // the authoritative line
  ```

  An absent or unsupported value leaves the default in place — it is **never** mapped onto a supported
  language, and a facility language with no pack never borrows the other language's pack (the existing
  rule, pinned in `queue-announcement-published-pack.test.mjs:327`).
* The resolved `language` is **returned on every answer**, including every fallback. That is what makes
  the rest of the path consistent: the panel can switch the controller, so the spoken clips *and* the
  delivery claim agree with the language actually in force.

### 3.2 `frontend/components/queue/QueueAnnouncements.js`

* `getLocale()` no longer names the announcement language. It is `localeLanguage`, copied into a `let`
  that the server answer replaces: `let language = localeLanguage;`
* The bundled catalogue is fetched **once** and *described* per language (`builtinFor(lang)`), because it
  is already language-neutral — one `manifest.json`, both locales, every segment id prefixed `<lang>.`.
* After the read: the resolved language is adopted (`published.language`, validated against `'en'`/`'bn'`),
  the built-in descriptor is **re-described for that language** before `resolveAnnouncementConfig` runs,
  and `controller.setLanguage(language)` is called **before** `controller.refresh()`.
* `pages/queue.js` needed **no change**: its delivery claim already reads `language: state.language`, so
  switching the controller is what carries the facility language into the audit record.

### 3.3 What was deliberately *not* done

* **No backend change.** The server was already correct; changing it would have been the wrong fix.
* **No new request parameter.** The request carries no language at all, so there is nothing a client
  could tamper with — a stronger property than validating a client-supplied value.
* **No change to the fallback policy.** When the read is refused (401/403/network/malformed), the
  panel still announces in the operator's locale and reports the reason honestly. A terminal that cannot
  read its configuration is still a working terminal; claiming to know the facility language there would be
  a guess, and the codebase's documented position is that the terminal never guesses.
* **No configuration change.** Enabling Bangla for a live facility is `PUT …/announcement-config`, a
  business-data act requiring its own approval (§13.5). It was not performed, so §6 records the live
  Bangla demonstration as **outstanding**.

## 4. Tests — exact commands and real results

New suite: `frontend/tests/queue-announcement-facility-language.test.mjs` — **13 tests, 13 pass**.

```
cd frontend
node --disable-warning=MODULE_TYPELESS_PACKAGE_JSON --test tests/queue-announcement-facility-language.test.mjs
ℹ tests 13 · pass 13 · fail 0 · cancelled 0 · skipped 0 · todo 0 · duration_ms 164.4
```

| # | Required case (assignment §5) | Test | Result |
|---|---|---|---|
| 1 | operator UI English, facility Bangla | *operator UI English, facility Bangla: the facility speaks Bangla* | pass |
| 2 | operator UI Bangla, facility English | *operator UI Bangla, facility English: the facility speaks English* | pass |
| 3 | both match | *operator and facility languages agree: nothing changes* | pass |
| 4 | facility language missing | *a facility language that is missing falls back, it is not guessed* | pass |
| 5 | unsupported facility language | *an unsupported facility language is ignored, never spoken and never mapped* + *announcementLanguage accepts exactly the languages the backend declares* | pass |
| 6 | pack available in the resolved language | *a pack published in the resolved language is the pack used* | pass |
| 7 | pack unavailable, fallback required | *no pack in the resolved language never borrows the other language* + *the bundled catalogue really can speak Bangla, so the fallback is honest* | pass |
| 8 | tenant/facility isolation | *the terminal reads its own tenant, and no other* + *a terminal with no session organisation reads no pack at all* | pass |
| 9 | client locale cannot override | *the operator locale is a default in the panel, never the decision* | pass |

The assertions are behavioural where behaviour is observable without a DOM: the fake API records every
path requested, so cases 1, 2, 6 and 7 assert **which language's clips were fetched** — not merely a
returned string. Case 7 additionally proves the fallback is honest by resolving real segments out of the
shipped `public/audio/manifest.json` in Bangla (and in English) through `segments.js`.

**Regression sweeps — re-run for this report, nothing else moved.**

| Command | Result |
|---|---|
| `node --test tests/queue-announcement-*.test.mjs tests/queue-announcements-boundary.test.mjs tests/voice-pack-*.test.mjs tests/doctor-scope-ui.test.mjs tests/doctor-name-announcement-settings.test.mjs` | **tests 301 · pass 300 · fail 0 · skipped 1** |
| `node --test tests/*.test.mjs` (whole frontend suite) | **tests 990 · pass 988 · fail 0 · skipped 2** |
| Babel parse of both edited files with Next's bundled parser | `components/queue/QueueAnnouncements.js` **OK**; `lib/announcements/published-pack.js` **OK** |

**The two skips are stated, not hidden.** Both are the `next/dist/build/swc` JSX-transform assertion in
`queue-announcements-boundary.test.mjs`, skipped because this install carries no `next/dist/build/swc`.
The JSX of the edited component was therefore parsed with the Babel parser Next ships
(`next/dist/compiled/babel/parser`, `sourceType: 'module'`, `plugins: ['jsx']`) — a real parse, but **not**
the project's own gate. A `next build` is recorded as outstanding in §6.

## 5. Security and invariants reviewed

| Risk (assignment §10) | Assessment |
|---|---|
| client-supplied tenant | unchanged and untouched: `const organizationId = (user && user.organization_id) \|\| '';`, no router, no query, asserted by test |
| client-supplied language bypass | **structurally impossible now**: the request carries no language, and when the server answers, its answer wins |
| cross-tenant disclosure | unchanged: the narrow route's `_scoped_org` answers **404** for a foreign tenant; the terminal only ever asks its own path (asserted) |
| pack substitution | refused, and now pinned *in the facility language*: no pack for the resolved language ⇒ built-in in that language, never the other language's pack |
| audit integrity | the delivery claim now records the language actually spoken (`language: state.language`), which was previously the operator's locale — an accuracy **improvement** to the trail, not a weakening |
| RBAC | **no permission, role or gate changed.** The read stays `queue.view`; nothing was widened to make the UI work |
| secrets | none introduced; no DSN, token or credential appears in any artefact |
| bilingual functionality | English behaviour is unchanged when the facility language is `en` or unset (case 3 and the whole 990-test suite) |

## 6. Limitations and what remains open

1. **Live Bangla demonstration is outstanding.** No database write was authorised, so no organisation's
   announcement language was changed. The defect is fixed in code and proven by tests; a *patient audible*
   Bangla verification needs (a) a PO-approved `PUT …/announcement-config` setting a demo organisation's
   language to `bn`, or a Bangla-configured organisation that already exists, and (b) a human listener —
   `AMSDP_P3A6_10` established that audibility is the PO's statement to make, not the agent's.
2. **`npx next build` was not run in this package.** The suites and the Babel parse pass; a production
   build is the remaining automated gate for these two files.
3. **Asserted on the source, not exercised at runtime:** the ordering `setLanguage → refresh` is pinned by
   source assertion; the re-render it causes is not exercised, because this project has no DOM/React
   renderer harness for the panel.
4. **`amsdp`/`amsdp_demo` were not touched.** No backend test was run, so the 25 PostgreSQL-backed
   voice-pack API cases remain **unexecuted** (`.clinerules` §13.5; the D-2 gate is unchanged).
5. **F-5, F-6/U-D3, F-7…F-10 and O-P3A6-15…O-P3A6-21 are untouched** by this package.

## 7. Governance and skill compliance (`.clinerules` §6)

* **Precedence applied (§1):** verified runtime state (branch, HEAD and working tree inspected before
  editing) → approved business rules → governance → adapted agent rules → general defaults. No conflict
  arose: the business requirement (the facility's language governs) and the platform behaviour already
  agreed, so no clarification was needed.
* **Routing (§4):** domains — *Frontend UI* (`saas-frontend-ux.md` as adapted, shared components, i18n),
  *Queue/scheduling/workflow* (Business Rules Parts V–VII), *Multi-tenant data* (org/facility isolation),
  *Audit* (delivery record accuracy). Read for this task: `docs/governance/AMSDP_Docs_Index_V1.0.md`,
  `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md`, the P3A6-12 readiness assessment, the O-P3A6-13
  approval record, `backend/organization/announcement_config.py`, `backend/organization/voice_pack_policy.py`,
  and the announcement frontend modules and their suites.
* **Skills (§5):** **none installed** in this workspace (no `.clinerules/skills/`, `.claude/skills/` or
  repo `skills/`). **No skill is claimed.** The knowledge artefacts used were the AMSDP product,
  assessment and implementation documents named above.
* **Non-negotiables (§3):** no secret logged or exposed; server-side authorisation unchanged and still the
  boundary; tenant from the token; no second tenant column; audit trail neither rewritten nor deleted; no
  schema change; no capability claimed that was not run (the two skips, the absent build and the unexecuted
  API cases are stated).
* **Evidence (§7):** **IMPLEMENTED** — reachable from `useQueueAnnouncements`. **TESTED** — 13/13 new;
  300/301 and 988/990 in this tree, re-run for this report. **VERIFIED** — no independent second artefact
  yet (no live Bangla read on the host, no production build, no human listener); therefore **not VERIFIED**
  and **not ACCEPTED** (acceptance is the Product Owner's signature).
* **Execution boundaries (§9):** no destructive git command; both edited files were diffed in full and
  contain **only** this package's changes. The owner's uncommitted public-website material in `frontend/`
  (`components/AppShell.js`, `components/ui/Alert.js`, `lib/auth.js`, `pages/_app.js`, `pages/index.js`,
  `components/public/`, `lib/public/`, `pages/public/`, `pages/login.js`, `styles/public.css`,
  `tests/public-site.test.mjs`) was left untouched and is **not** part of this package.
* **Data safety (§13.5, §15.3):** no database act, no configuration change, no migration, no seed, no
  deployment. No business record was created, changed or removed.

## 8. Files

| File | Change |
|---|---|
| `frontend/lib/announcements/published-pack.js` | `announcementLanguage` + `DEFAULT_ANNOUNCEMENT_LANGUAGE` exports; `loadPublishedPack` adopts the server's resolved `language` and reports it on every answer; JSDoc states the pre-read-default contract and the built-in-descriptor rule |
| `frontend/components/queue/QueueAnnouncements.js` | the locale becomes a pre-read default; the bundled catalogue is described per language; the server's language is adopted before the pack is described; `controller.setLanguage(language)` before `refresh()` |
| `frontend/tests/queue-announcement-facility-language.test.mjs` | **new** — 13 tests covering all nine required cases plus the validator and the built-in-catalogue honesty check |
| `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` | **§111** — this package's execution record |
| `docs/governance/AMSDP_Docs_Index_V1.0.md` | **Revision 157** and the `implementation/` row |
