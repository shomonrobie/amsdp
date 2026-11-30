# AMSDP — Wave 8: documentation, handover and hackathon readiness

**Version:** 1.0 · **Date:** 2026-11-29 · **Scope:** Master Implementation Programme Wave 8
(final documentation and handover), closing the programme after Wave 7.
**Author:** implementation agent. **No item in this document is ACCEPTED**; acceptance is the
Product Owner's signature alone (MP-34).

---

## 1. The thirteen Wave 8 obligations, and where each one is discharged

| # | Obligation | Where discharged | Status |
|---|---|---|---|
| 1 | Update the Work Package Execution Register with evidence-backed statuses only | `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` **§30** (Wave 7) and **§31** (Wave 8) | done |
| 2 | Update the Docs Index per `.clinerules`, preserving the Windows-authoritative history | `docs/governance/AMSDP_Docs_Index_V1.0.md` **Revision 79**, appended after Revision 78 — Revisions 1–78 untouched | done |
| 3 | Update feature catalogue, limitations, deployment instructions and demo runbook where required | no edit required, with one exception explained in §3.4: the limitations report is **owner-controlled** and may not be edited | done, by reference |
| 4 | Record the exact Git commit/branch used for the tested build | §2 | done — and the working tree is **not** clean, which §2 states plainly |
| 5 | Record the migration head only from an authorised environment and read-back | §2.2 — the head is read from the **migration scripts** (`alembic heads`, offline), **not** from a live `alembic_version` table | done with that limitation stated |
| 6 | Document how to create/validate the synthetic demo dataset safely | §4.2 — `backend/seed/seed_demo.py` (idempotent, `--reset` guarded) + `docs/operations/AMSDP_Synthetic_Scenario_Runbook_V1.0.md` | done by reference |
| 7 | Document demo accounts/roles **without** exposing passwords or tokens | §4.3 — roles and where the owner's credential file lives; **no credential is reproduced** | done |
| 8 | Document the complete staff token-print and patient QR-scan workflow | §4.4 — `docs/implementation/AMSDP_Wave3_Token_Slip_and_QR_Implementation_Report_V1.0.md` (staff side) + `docs/operations/AMSDP_QR_Phone_Camera_Verification_Checklist_V1.0.md` (patient side) | done by reference, no duplicate written |
| 9 | Document known mock integrations and features not enabled | §5 | done |
| 10 | Document all remaining blockers and owner decisions | §7 | done |
| 11 | Produce a final completion matrix (IMPLEMENTED / TESTED / VERIFIED / ACCEPTED / BLOCKED / DEFERRED) | §6 | done |
| 12 | Do not mark any item ACCEPTED on the owner's behalf | §6 — the ACCEPTED column is empty for every row, deliberately | honoured |
| 13 | Provide a concise hackathon readiness report with evidence references and remaining risks | §8 | done |

---

## 2. The tested build

### 2.1 Branch and commit

| Fact | Value |
|---|---|
| Branch | `hackathon-mvp` (tracking `origin/hackathon-mvp`) |
| HEAD | `32ae59a4f42ddbf9dc70d5515d20965e9f3ef16f` — *"docs: OA-1 manifest, T-10 and OA-8/B-2 plans, reconciliation and deviation"* |
| Immediately preceding | `c6886cf` (T-10, collection no longer writes to the database), `1f16882` (the MP-38 translator fix) |
| Working tree | **106 entries: 24 modified, 82 untracked.** Every test result quoted in the Wave 7 report was produced by *this working tree*, i.e. HEAD + those uncommitted changes, and not by HEAD alone |
| Commits made in Waves 7–8 | **none** — no commit, no push, no tag was performed in either window |

The 82 untracked files are the accumulated, uncommitted delivery of Waves 1–7 (new service
modules such as `common/queue_view.py`, `common/pii.py`, `common/qr.py`,
`appointment/overbooking.py`, two new alembic revisions, the Wave 7 harness). **Nothing was
committed**, so a reader must not assume `32ae59a` alone reproduces the tested behaviour.

### 2.2 Database schema

| Fact | Value | How it was obtained |
|---|---|---|
| Current head | **`b8e4c1a7d930`** | `alembic heads`, run offline from `backend/` — it reads the revision graph, not the database (`var/w7_alembic_heads.txt`) |
| Branching | none — a single head, so the chain is linear | the same command |
| Applied state | **UNKNOWN** | `alembic_version` was never read: PostgreSQL `127.0.0.1:5433` is unreachable (B-5) and no authorised environment was available |

The distinction matters and is exactly the one the programme asked for: a head read from
scripts proves the chain has no fork; it does **not** prove any database has that revision
applied.


---

## 3. What changed in the documentation set, and what deliberately did not

### 3.1 Added

| Document | Purpose |
|---|---|
| `docs/implementation/AMSDP_Wave7_Acceptance_and_Security_Report_V1.0.md` | The W7 evidence: 105 paths / 145 operations, §11 gate by gate, §12 step by step, the authorization-boundary measurement, the persona matrix, and every blocked item named |
| `docs/implementation/AMSDP_Wave8_Documentation_Handover_and_Readiness_Report_V1.0.md` | This file |
| `_tools/amsdp_acceptance_probe.py` (code, not a document) | The database-free acceptance harness the Wave 7 report is built on |

`docs/` therefore moves from **206** to **208** `.md` files (measured: 207 present when the Wave 7
report was written and this one was not yet counted).

### 3.2 Register and index

* `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` — **§30** records Wave 7, **§31**
  records Wave 8. §1–§29 are preserved unchanged.
* `docs/governance/AMSDP_Docs_Index_V1.0.md` — **Revision 79** appended after Revision 78, with
  the Windows-authoritative Revision history intact and the `<!-- Revision 79 added … -->`
  marker closing the block.

### 3.3 Master programme

`docs/chatgpt/AMSDP_Master_Implementation_Programme_Task_List_V1.0.md` — the W7.1–W7.5 and
Wave 8 checkbox blocks carry annotations recording what was actually done, what was blocked and
why. The checkboxes that remain unmet are **left unticked**: an annotation is not a tick.

### 3.4 Not changed, on purpose

| Document | Why it was left alone |
|---|---|
| `docs/demo/AMSDP_Limitations_Report_V1.0.md` | **Owner-controlled** (`.clinerules` §11). It may be read and cited, not edited. The Wave 7 findings that *extend* it are carried in §7 of this report instead, so the owner decides what enters their document |
| `docs/demo/AMSDP_Demo_Credentials_V1.0.md` | **Owner-controlled**, and it holds credentials. Cited by path only |
| `docs/product/AMSDP_MVP_SCOPE_V1.0.md`, `AMSDP_Business_Rules_V1.0.md`, `docs/architecture/AMSDP_System_Architecture_V1.0.md` | **Owner-controlled**. The MVP §11 gate was *applied*, never relaxed, and not one word of it was edited to fit what the environment could prove |
| `ai_factory/docs/**` | Out of tree by owner decision O-1; no AMSDP report belongs there |

No document was moved, renamed, consolidated or deleted, so **no migration-manifest entry is
owed** for either window.

---

## 4. Handover: how to run, seed, sign in and demonstrate

### 4.1 Operate the stack

| Need | Document |
|---|---|
| Restart / redeploy the demo | `docs/deployment/AMSDP_Platform_Restart_and_Redeploy_Runbook_V1.0.md` |
| Auto-start and demo-data recovery | `docs/deployment/AMSDP_Auto_Start_and_Demo_Data_Recovery_V1.0.md`, scripts `_tools/amsdp_autostart.sh`, `_tools/amsdp_stack.sh`, `_tools/amsdp_rebuild.sh` |
| Backup / restore | `_tools/pg_backup.sh`, `_tools/pg_restore_test.sh` (documented; **the restore test has not been run in this window**) |
| Sign in as a demo user | `docs/operations/AMSDP_Demo_Account_Operator_Guide_V1.0.md`, `_tools/verify_demo_login.sh` |

### 4.2 Create and validate the synthetic dataset

`backend/seed/seed_demo.py` is the only sanctioned way to build demo data. Its own docstring is
the specification, and it is deliberately hard to misuse:

* **idempotent and non-destructive by default** — one organisation, two branches, floors /
  departments / rooms, a bilingual symptom catalogue, six staff accounts (one per canonical
  role), ten doctors, thirty patients, one schedule per doctor, a rolling −3…+3 day appointment
  window regenerated on every run, and today's queue for the two busiest doctors;
* `--reset` **refuses to run** unless `AMSDP_ALLOW_DESTRUCTIVE_SEED=1` and never runs when
  `AMSDP_ENV=production`;
* the append-only audit trail is **never deleted**; an organisation that has produced an audit
  record is retained as an audit-only husk, and the reset prints both counts.

Escalation and cancellation populations are described in
`docs/operations/AMSDP_Synthetic_Scenario_Runbook_V1.0.md`. **Not executed in this window** — it
needs the database (B-5).


### 4.3 Demo accounts and roles, without secrets

The canonical roles are `super_admin`, `org_admin`, `branch_admin`, `receptionist`, `doctor` and
`assistant` (`backend/common/permissions.py`), plus the separate platform domain
(`platform_admin`, `platform_ops`, `platform_support`). The seed creates **one staff account per
canonical role**; the usernames, roles and any passwords live in the **owner-controlled**
`docs/demo/AMSDP_Demo_Credentials_V1.0.md`, which this report cites and does not reproduce.

What the Wave 7 window *can* say about those accounts without touching a password: the
capability each role holds was asserted from the matrix — 50 assertions, allowed and denied, all
passing (§4.5 of the Wave 7 report). What it **cannot** say is that any of them can sign in right
now, because login needs the staff table.

### 4.4 The two halves of the patient-visible workflow

| Half | Where it is documented | What it still needs |
|---|---|---|
| **Staff side** — token allocation and the printed slip | `docs/implementation/AMSDP_Wave3_Token_Slip_and_QR_Implementation_Report_V1.0.md`; routes `GET /api/v1/queue/{entry_id}/slip` and `POST /api/v1/queue/{entry_id}/slip/print`; page `/slip/[entryId]` | a printer. Numbering rules themselves are **TESTED** (`test_token_numbering.py`, 20 passed) |
| **Patient side** — QR scan and tracking | `docs/operations/AMSDP_QR_Phone_Camera_Verification_Checklist_V1.0.md`; routes `GET /api/v1/track/{token}` and `/qr`; page `/track/[token]` | a phone camera. The workflow logic is **TESTED** (`test_wave3_qr_workflow.py`, 28 passed) |

No new document was written for either half: the material exists, and `.clinerules` §11 asks for
existing folders and documents to be reused rather than duplicated.

---

## 5. Mock integrations and features that are not enabled

| Area | State | Consequence for a demonstration |
|---|---|---|
| Notifications / SMS | provider defaults to the **`mock`** implementation; nothing leaves the host. `GET /api/v1/orgs/{org_id}/notification-status` reports the configured provider | a demo shows the *decision* to notify and the recorded outcome, never a real message |
| Announcement voice | the queue terminal speaks the **bundled catalogue**, not the operator's published pack (**O-W6.1-3**, carried from W6) | a published voice pack can be uploaded, appointed and versioned, but the terminal will not speak it |
| Audibility | **never listened to** (O-W6.1-1) | no claim of an audible announcement in any report |
| External voice provider | not implemented | — |
| Payments / billing | out of MVP scope | — |
| National health interoperability | out of MVP scope, and cannot be claimed (MVP §12 closing paragraph) | — |
| Dependency scanning | no tool installed (O-W7.5-1) | supply-chain assurance is manual |
| Public-display load | six concurrent pollers never measured (O-W7.3-1) | do not claim a load figure |

---

## 6. Final completion matrix

Legend: **I** = IMPLEMENTED (code exists and is reachable) · **T** = TESTED (named tests pass in
this tree) · **V** = VERIFIED (an independent artefact confirms it) · **B** = BLOCKED (evidence
cannot be produced in this environment) · **D** = DEFERRED (by owner decision) ·
**A** = ACCEPTED (owner signature) — **the A column is empty throughout, by rule.**

| Item | I | T | V | B | D | A |
|---|---|---|---|---|---|---|
| Service surface (8 services, 105 paths / 145 operations) | ✔ | | ✔ | | | |
| Sign-in and server-side authorization | ✔ | ✔ | ✔ (denial direction) | ✔ (allowed direction) | | |
| Role / capability matrix, 6 canonical roles | ✔ | ✔ (50 assertions) | ✔ | | | |
| Org, branch, staff, facility, schedule configuration | ✔ | ✔ (contract suites) | | ✔ (journeys) | | |
| Patient registration and search | ✔ | | | ✔ | | |
| Booking, overbooking ceiling, reschedule, transfer | ✔ | ✔ (54 contract) | | ✔ | | |
| Walk-in and unified queue | ✔ | ✔ (46 contract) | | ✔ | | |
| Token numbering | ✔ | ✔ (20) | | ✔ (print) | | |
| Token slip, staff print route | ✔ | ✔ (35) | | ✔ (printer) | | |
| QR tracking token, scan page, revocation | ✔ | ✔ (28) | | ✔ (camera) | | |
| Queue display board and display admin | ✔ | | | ✔ (26 errors, no browser) | | |
| Announcements and delivery outcomes | ✔ | ✔ (W6 contract) | | ✔ (audibility) | | |
| Dashboard aggregates and denial audit (MP-46) | ✔ | ✔ (18) | | ✔ (live read-back) | | |
| Operational reports and CSV (MP-22/23/45) | ✔ | | | ✔ | | |
| Audit completeness (priority, overbooking, cancellation, schedule) | ✔ | ✔ (15 + 46 + 54 + 42) | | ✔ (DB read-back) | | |
| Tenant isolation and branch scope | ✔ | | | ✔ | | |
| Concurrency / capacity transactions | ✔ | | | ✔ | | |
| Rate limiting and token expiry | ✔ | | | ✔ (5 failed on connect) | | |
| Bangla / Unicode end to end | ✔ | ✔ (frontend i18n) | | ✔ (storage) | | |
| Secrets not committed | ✔ | | ✔ | | | |
| Migration chain linear, one head | ✔ | | ✔ (offline) | ✔ (apply/read-back) | | |
| Backup / restore | ✔ (scripts) | | | ✔ (restore run) | | |
| Frontend suites and production build | ✔ | ✔ (684 / 0 fail; 14/14 pages) | ✔ | | | |
| MP-38 translator fix | ✔ | | ✔ (commit present) | ✔ (browser) | | |
| MP-30 handoff human trial | ✔ | | | ✔ | | |
| MP-21 subscription lifecycle | | | | | ✔ (PO-07) | |
| MP-26 distribution, MP-27 analytics | | | | | ✔ | |
| MP-32 rehearsals | | | | ✔ | | |
| Owner acceptance of anything | | | | | | **—** |


---

## 7. Remaining blockers and owner decisions

| Id | Blocker | Effect | Who can clear it |
|---|---|---|---|
| B-5 | PostgreSQL `127.0.0.1:5433` unreachable | 1 025 backend tests cannot start; every journey in MVP §12 is unexecuted; the applied migration revision is unknown | infrastructure / a demo database authorisation |
| O-W7.1-1 | the synthetic demo database was not authorised in this window | as above | Product Owner |
| O-W7.2-1 | MP-38 remains source-verified only | display-page rendering unobserved | a browser session after an authorised rebuild |
| O-W7.4-1 | MP-32 rehearsals and human audibility outstanding | no timing, no hesitation log, no audible proof | a room and a person |
| O-W7.5-1 | no dependency-scanning tool installed | manual supply-chain review only | an approved CI change |
| O-W6.1-3 | queue terminal speaks the bundled catalogue, not the published pack | published packs are managed but not spoken | a design decision plus a listening test |
| O-W6.1-1 | audibility never tested | no claim of audibility anywhere | a listening test |

**Owner decisions still open** (carried unchanged from W6 and earlier; this window chose none of
them): PO-07 (subscription lifecycle), MP-26 distribution authorisation, MP-27 analytics scope
inside Business Rule §43, and the Bangla dataset licensing question. The earlier count of twelve
outstanding decisions is preserved; Waves 7–8 **added** the O-W7 items above rather than
resolving any prior one.


---

## 8. Hackathon readiness

### 8.1 What is demonstrable today, with evidence

1. **The product is built.** Eight services expose 105 paths and 145 operations; a Next.js
   frontend compiles 14/14 static pages including `/queue-display/[org]/[branch]`,
   `/track/[token]` and `/slip/[entryId]` (`var/w7_frontend_build.txt`).
2. **The rules are tested without a database.** 305 backend tests pass across the contract,
   policy, numbering, slip and QR modules; 684 frontend tests pass with 0 failures.
3. **The boundary is real.** 141 of 145 operations refuse an unauthenticated caller; the four
   exceptions are one public login and three intentionally public reads, all of which then fail
   on the database rather than returning data (`var/w7_acceptance_report.json`).
4. **The schema chain is linear** — one head, `b8e4c1a7d930`.
5. **No secret is committed**, and the redaction module is installed on the two services that
   mint tokens.

### 8.2 What is **not** demonstrable today

Anything that requires a row in a table: signing in, booking, check-in, queue movement, tokens,
audit history, reports, displays, tenant isolation. Anything that requires eyes or ears:
browser rendering, the display boards, a phone camera, an audible call. Anything that requires
two clean runs with real people: the rehearsals.

**The honest headline for a hackathon audience:** this is a complete, tested implementation whose
end-to-end demonstration is pending a database, a browser and a person. Presenting it as a
working demo without those three would be a misrepresentation, and MVP §12's closing paragraph
forbids exactly that kind of claim.

### 8.3 Ranked risks

| Rank | Risk | Mitigation that would change it |
|---|---|---|
| 1 | No database ⇒ no live demo | authorise a synthetic demo instance; then run `_tools/amsdp_acceptance_probe.py check` against the live stack and the MVP §12 script |
| 2 | Display board unverified in a browser (MP-38) | rebuild from a revision containing `1f16882` and open both public URLs |
| 3 | Rehearsals never run (MP-32) | two timed runs with the intended personas; capture hesitations |
| 4 | Published voice packs are not spoken (O-W6.1-3) | decide the wiring, then listen |
| 5 | No supply-chain scanning | add `pip-audit` / `npm audit` to CI |
| 6 | Backup/restore never exercised | run `_tools/pg_restore_test.sh` on a disposable database |

---

## 9. Governance and skill compliance

* **Documents read before acting:** `docs/governance/AMSDP_Docs_Index_V1.0.md` (Revisions 76–78
  re-read before appending 79), the programme's Wave 7 and Wave 8 sections and the MP
  cross-reference table, `docs/product/AMSDP_MVP_SCOPE_V1.0.md` §11–§12, and the existing demo /
  deployment / operations document titles before deciding not to duplicate any of them.
* **Domains routed** (`.clinerules` §4): documentation placement and indexing → §11 and §12 of
  `.clinerules` plus the Docs Index and the migration manifest; deployment/infrastructure →
  `saas-cicd-workflow` (adapted, honest CI state); audit/reporting → `saas-observability`
  (adapted, redaction and denial recording).
* **Skills: none installed.** No skill was used, claimed or simulated; the governance documents
  were the substitute (`.clinerules` §5).
* **Non-negotiables honoured:** no credential, token or key is quoted in either Wave 7 or Wave 8
  report; owner-controlled documents were read and cited but **not modified**; the audit trail was
  never deleted, truncated or rewritten; no migration was authored; no production schema was
  touched; nothing was committed, pushed or deployed; the 404-not-403 isolation rule and the
  server-side authorization rule were treated as binding and are reported on, not assumed.
* **Evidence standard (§7):** every status above is IMPLEMENTED, TESTED, VERIFIED, BLOCKED,
  DEFERRED or (never) ACCEPTED, and each cites a captured artefact. Two figures in the Wave 7
  report were **corrected during the window** rather than left to look tidy: the 47-route surface
  (actually 105 paths) and the receptionist's `queue.manage` denial (the matrix was right, the
  draft test was wrong).
* **Where written:** `docs/implementation/`, per `.clinerules` §11. No file moved, renamed or
  deleted; no migration-manifest entry owed.

---

## 10. Closing statement

Waves 7 and 8 produced **two documents, one harness and no product code change**. That is the
honest shape of a final window in an environment without a database, a browser, a printer, a
camera or a person: the acceptance evidence that *could* be captured was captured and quantified,
and the evidence that could not be captured is named individually rather than implied away.

Nothing in this programme is ACCEPTED. The Product Owner remains the only signatory (MP-34), and
the items waiting for that signature are listed in §6 and §7.
