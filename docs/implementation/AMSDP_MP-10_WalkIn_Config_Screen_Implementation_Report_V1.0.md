# AMSDP — MP-10 Walk-In Placement Settings Screen: Implementation Report V1.0

> **Task ID:** `AMSDP-W4.1-MP10-SCREEN-2026-11-28`
> **Date:** 28 November 2026 · **Branch:** `hackathon-mvp` · **Baseline HEAD:** `32ae59a`
> **Programme:** **W4.1** (MP-10 walk-in configuration screen), executed immediately after the Wave 3 window.
> **Report location:** `docs/implementation/` (`.clinerules` §11).
> **Status:** **IMPLEMENTED + TESTED (frontend rules + source contract, production build).**
> **Nothing is VERIFIED**: the screen has not been operated against a real deployment, and the endpoint it calls
> needs PostgreSQL, which remains **BLOCKED (B-5)**.

---

## 1. What the API already decided (and what the screen therefore may not)

`backend/organization/walk_in_config.py` (delivered with MP-10) implements BR §25 in full: `GET` for any member
of the organization, `PUT` for `org.manage`, platform-only narrowing of `allowed_walk_in_policies`, validation of
the policy, the reserve mode and the reserve value, and an audit event `walk_in_config.updated` with before/after.
Writing the policy touches no queue row — placement is computed at insertion time, so a change is prospective.

The screen is therefore a **mirror**, not a second authority. It reads the option set from the server, shows the
server's own limits, sends only what changed, and displays the server's refusal text verbatim.

| BR §25 sentence | Where it is enforced |
|---|---|
| *"Super Admin defines available options/limits"* | `allowed_walk_in_policies` is platform-only in the API; the screen never sends or offers it |
| *"Facility Admin selects policy"* | `PUT` requires `org.manage`; the screen disables its controls without it **and** says why |
| *"Only authorized users may change it"* | the capability is checked server-side; a disabled control is not the boundary |
| *"Changes are audit logged"* | `walk_in_config.updated` with `before`/`after` — and a no-op save sends nothing, so it writes no row |

---

## 2. Files

| File | Lines | Bytes | Change |
|---|---:|---:|---|
| `frontend/lib/queue/walk-in-config.js` | 189 | 8 129 | **New.** `configPath`, `readView`, `policyChoices`, `policyHintKey`, `needsReserve`, `reserveLimit`, `draftFrom`, `pendingChanges`, `isDirty`, `buildUpdate` |
| `frontend/pages/queue-settings.js` | 165 | 7 060 | **New.** The screen: load, choose, reserve control, save, cancel, loading/empty/error/success states, read-only mode |
| `frontend/lib/i18n.js` | 1 048 | 91 736 | **+20 keys in each language** (38 added lines) |
| `frontend/components/AppShell.js` | 146 | 6 840 | **+4 lines.** `/queue-settings` navigation entry for `queue.view` / `org.manage` |
| `frontend/tests/queue-settings.test.mjs` | 197 | 9 470 | **New.** 14 tests |

No backend file changed — the API, its validation, its permissions and its audit event already existed.

---

## 3. What the screen does, and what it deliberately does not

**Does:** loads the facility's effective policy; offers only the allowed options, each with a one-line
explanation; shows the reserve control only for `reserved_capacity`, bounded by the server's `limits`; sends the
changed fields only; refuses locally the two things the server would refuse (a policy outside the allowed set, a
reserve value outside the range) so the operator gets an immediate sentence instead of a round trip; shows the
server's own message for everything else; disables its controls and states the capability requirement for a
reader.

**Does not:** offer the platform-only option set; choose the organization (it comes from the token); invent a
default policy (it takes the server's `end_of_queue` fallback); move any waiting patient; write an audit row for
a no-op save.

Two bugs were found and fixed by the tests before the screen shipped:

1. `buildUpdate` first normalised the view twice, so a **no-op save looked like a change** (`walk_in_policy:
   end_of_queue`) — the exact outcome the function exists to prevent. The module now accepts either the raw
   server payload or a normalised view through one `normalise` helper.
2. A reserve value of `2.5` was silently **truncated to 2**; it is now carried as entered and refused by the
   integer check, so the operator never gets a value they did not choose.

---

## 4. Evidence

| Command | Result |
|---|---|
| `node --test tests/queue-settings.test.mjs` | **14 tests, 14 pass** |
| `npm test` (whole frontend suite) | **`tests 560 · pass 558 · fail 0 · skipped 2`** (546 + 14; the two skips pre-date this window) |
| `npm run build` | **Compiled successfully**; `/queue-settings` **1.25 kB** |

The 14 tests cover: normalisation and the server fallback; the offered options being the server's set; every
policy label and hint in both languages; a no-op save carrying nothing (both input shapes); only the changed
field travelling; the reserve travelling with its mode; out-of-range and non-integer values refused before the
request; a disallowed policy refused; the reserve control appearing only for its policy; every refusal key
existing; the endpoint path and `PUT` body; the `org.manage` gate on both sides; the platform-only field never
built by the screen; the prospective-only statement; and the navigation entry.

**Not run:** the screen against a live organization (`GET`/`PUT` need the database), and a real audit read-back of
`walk_in_config.updated`. Both stay IMPLEMENTED, not VERIFIED.

---

## 5. Governance and skill compliance

| Requirement | How it was met |
|---|---|
| `.clinerules` §2 routing | frontend-UI and backend-API rows of §4 applied; the API was read before the screen was written |
| §3 non-negotiables | the organization comes from the token; the capability is enforced server-side and the UI only mirrors it; no control is the authorization boundary |
| §4/§5 skills | **none installed** — no skill is claimed; the governance documents and the existing API were used |
| §6 compliance | this section, with the real run results in §4 |
| §7 evidence | IMPLEMENTED / TESTED only; no VERIFIED or ACCEPTED claim |
| §9 boundaries | no deploy, no restart, no database contact, no commit |
| §11 placement | `docs/implementation/`; new file, no collision |

---

## 6. Placement and index

- This report: `docs/implementation/AMSDP_MP-10_WalkIn_Config_Screen_Implementation_Report_V1.0.md` (new).
- `docs/governance/AMSDP_Docs_Index_V1.0.md`: **Revision 70**.
- `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md`: **WP-06**.
- `docs/chatgpt/AMSDP_Master_Implementation_Programme_Task_List_V1.0.md`: W4.1 items ticked or annotated.

| *"apply prospectively; must not silently reorder an active queue"* | the write touches no queue row; the screen states this (`wcProspective`) |
