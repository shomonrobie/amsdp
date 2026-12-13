# AMSDP — Product Owner Decision Record `POB-28`: `Q-P` Resolution and Approval of Architecture V1.3.3

**Document ID:** `AMSDP_POB-28_Q-P_Resolution_and_Architecture_V1.3.3_Approval_Decision_Record_V1.0`
**Version:** 1.0
**Date:** 2026-12-11
**Authorisation:** `AMSDP-PO-APPROVAL-WPA1-01`
**Issued by:** the Product Owner
**Recorded by:** Cline (agent), on the Windows development workstation — *recorded*, not decided
**Status:** `APPROVED` (Product Owner), `RECORDED` (agent)
**Evidence level:** `DOCUMENTARY` — this record cites the Product Owner's instruction and the documents it touches.
It measures nothing about the running system, and it changes no code, schema, data, migration, seed or configuration.

---

## §A — Recording notice

### A.1 What this document is

This is the **register entry for `POB-28`**. It records, in the Product Owner's terms, (a) the formal approval of
`AMSDP_RBAC_Multi_Tenancy_and_Self_Service_Onboarding_Architecture_V1.3.3.md` as a **design**, (b) the resolution of
the open question `Q-P`, and (c) the authorisation of the strictly read-only work package **`WPA-1`**.

It adds no requirement of its own. Where it states a decision, the decision is the Product Owner's and is reproduced
in §B; where it states a consequence, it cites the document or the measurement that carries it.

### A.2 Source of record

The instruction of 2026-12-11, authorisation **`AMSDP-PO-APPROVAL-WPA1-01`**, containing:

1. the formal approval of Architecture V1.3.3;
2. the approved resolution of `Q-P`, in seven points (§B);
3. five required recording actions (§B.3);
4. the authorisation of `WPA-1`, strictly read-only, with an explicit prohibition list;
5. the hand-off: produce the `WPA-1` inventory and completion report, then reassess the remaining VS-01 gates and
   proceed autonomously under the standing AI Delegation Loop once the applicable gates pass.

### A.3 Register position and identifier allocation

| Register element | Where it lives | Range |
|---|---|---|
| Product Owner decision baseline (verbatim reproduction of the PO document) | `docs/decisions/AMSDP_Owner_Decisions_Baseline_10_December_2026_V1.0.md`, Part B | `POB-01`…`POB-26` |
| Mandatory-mobile / SMS-first authentication decision | `docs/decisions/AMSDP_POB-27_Mandatory_Mobile_and_SMS_First_Authentication_Decision_Record_V1.0.md` | `POB-27` |
| **This decision** | **this document** | **`POB-28`** |
| Earlier owner-decision records (pre-`POB` numbering) | `docs/decisions/AMSDP_Owner_Decisions_25_November_2026_V1.0.md`, `…_26_November_2026_V1.0.md`, `…_2_December_2026_V1.0.md`, `AMSDP_Owner_Decisions_Q1_Q6_V1.0.md` | historical, unchanged |

**Identifier check performed before allocation.** A recursive search of `docs/` for `POB-28` returned only the two
citations this task itself created (the V1.3.3 approval overlay and matrix §5.1); no prior decision used `POB-28`.
`POB-27` is the highest identifier in use, so `POB-28` is the next valid one. **No existing identifier was reused or
renumbered.**

**Why the baseline is not edited.** Part B of the 10 December baseline is a *verbatim reproduction* of the Product
Owner document, and Part A is the recording notice of that single act. Appending a new decision row inside either
Part would break the reproduction and destroy the one property that makes the baseline trustworthy. This record
follows the precedent `POB-27` set: **one decision, one dated record, in `docs/decisions/`, cited from the documents
it governs** and indexed in `docs/governance/AMSDP_Docs_Index_V1.0.md`.

### A.4 What this act does, and does not do

**Does:** records the approval; records the `Q-P` resolution; marks `Q-P` resolved in the architecture reconciliation
records; authorises and records the read-only `WPA-1`; supports the `GATE-ARC` verdict.

**Does not:** authorise `WPA-2`…`WPA-13`; authorise any code, schema, data, migration, seed or deployment change;
answer `Q-A`, `Q-O`, `Q-S` or `Q-P`(c); alter the evidence level of any statement in V1.3.3; commit or push anything by
itself.

### A.5 Precedence

Inside this document, in order: (1) §B — the Product Owner's decision, reproduced; (2) the documents §B names;
(3) this record's own commentary. If the commentary and §B disagree, **§B governs and the commentary is the defect.**

---

## §B — The decision

### B.1 Approval of the architecture

The Product Owner **approves** `AMSDP_RBAC_Multi_Tenancy_and_Self_Service_Onboarding_Architecture_V1.3.3.md`
(Revision 7) **as a design**, together with the approved resolution of `Q-P` below. The approval is dated 2026-12-11 and
is recorded in the PO Review Reconciliation Matrix §9 (`docs/architecture/AMSDP_Architecture_V1.3.3_PO_Review_Reconciliation_Matrix_V1.0.md`)
and in the approval overlay at line 17 of the architecture document itself.

### B.2 The resolution of `Q-P` — seven points, verbatim in substance

| # | Decision | Identifier |
|---|---|---|
| 1 | **Mobile number is mandatory for every AMSDP user account.** | `D-P28-1` |
| 2 | **Signup requires a password.** | `D-P28-2` |
| 3 | **Login requires password + SMS OTP.** | `D-P28-3` |
| 4 | **Mobile verification is required before account activation.** | `D-P28-4` |
| 5 | **Email is not a substitute for mobile verification or SMS OTP.** | `D-P28-5` |
| 6 | **Existing demo accounts without mobile numbers must complete mobile enrollment before using the new login flow.** | `D-P28-6` |
| 7 | **No fabricated mobile numbers, verification status or OTP results.** | `D-P28-7` |

**What these seven points answer, and what they leave standing.** `Q-P`(a) — *both factors at sign-in* — is answered
by `D-P28-2` and `D-P28-3`. `Q-P`(b) — *existing accounts without a mobile* — is answered **as policy** by `D-P28-6`
(enrol first; never a password-only path) and reinforced by `D-P28-7`. `Q-P`(c) — *which identifier resolves an
**ambiguous** mobile, where two accounts share a handset* — is **not** answered by any of the seven, and is carried
forward as residual `R-P28-1` (§E). `Q-A` (provider), `Q-O` (email as an optional profile field) and `Q-S` (OTP policy
numbers) are untouched.

### B.3 The five recording actions the instruction required, and where each was done

| # | Required action | Performed at | State |
|---|---|---|---|
| 1 | Record the formal PO approval (§8 or an equivalent dated approval record) | Reconciliation Matrix **§9** (dated approval record) + §8 amendment note + V1.3.3 **line 17** approval overlay | **DONE** |
| 2 | Record the `Q-P` resolution in the authoritative PO decision register; allocate the next valid identifier; reuse none | this document, §A.3 and §B.2 | **DONE** — `POB-28` |
| 3 | Update `Q-P` to resolved in the architecture reconciliation records; preserve history | Matrix **§5.1** (new, additive); the original `Q-P` row in §5 is **unchanged**; V1.0–V1.3.2 untouched | **DONE** |
| 4 | Update the Docs Index, additively | `docs/governance/AMSDP_Docs_Index_V1.0.md`, current revision (two new rows, no rewrites) | **DONE** |
| 5 | Confirm `GATE-ARC` | Matrix §9.1 — **`GATE-ARC: PASS`** | **DONE** |

---

## §C — Authorisations granted, and their boundaries

### C.1 `WPA-1` — authorised, and authorised only as a read-only act

The Product Owner **explicitly authorises** Cline to execute `WPA-1`. `WPA-1` must:

1. inventory all relevant API routes and handlers;
2. identify read/write behaviour and tenant scope for each;
3. map routes to required capabilities and authorisation checks;
4. identify platform-plane versus tenant-plane routes;
5. identify tenant-context sources and potential cross-tenant exposure;
6. identify missing, duplicate or inconsistent authorisation coverage;
7. produce the route inventory and evidence required by VS-01.

During `WPA-1` it **must not** modify application code, frontend files, database schema, data, migrations or seeds, and
it must not begin behaviour-changing implementation.

### C.2 What `WPA-1` therefore may do

Read the repository statically; read live, non-mutating endpoints (health, readiness and schema documents); read the
database **read-only** where a count is the evidence required; write its own documentation under `docs/`.

### C.3 What remains unauthorised

| Act | State |
|---|---|
| `WPA-2`…`WPA-13` (any behaviour change) | **NOT AUTHORISED** — each needs its own authorisation |
| `WPA-7`, `WPA-13` (signup / sign-in rebuild) | **BLOCKED** on `Q-A`, `Q-S` and the not-yet-passing `GATE-TESTDB` |
| Any migration, DDL, seed, backfill, reset or restore | **NOT AUTHORISED** (`.clinerules` §13.5, §15.3) |
| Any change to `staff_users.mobile` data — including the 1,720 rows without a mobile | **NOT AUTHORISED** — `D-P28-6` sets policy, not a data act |
| Any deployment | **NOT AUTHORISED** by this record (`.clinerules` §15 governs separately and is not engaged) |
| `D-PICK-1` (branch `907face5-2ae0-4e26-9830-81773292ecfb`) | **STILL A PROPOSAL** — not approved by this record |

### C.4 The hand-off the instruction set

Produce the `WPA-1` inventory and completion report in the established documentation location, recording route counts,
classifications, evidence and unresolved findings. Then reassess the remaining VS-01 gates, **including `GATE-TESTDB`
and `GATE-PROTECTED-FE`**, and proceed autonomously with the next eligible work package under the standing AI
Delegation Loop when its applicable gates pass — without asking for another general implementation authorisation.

**Recorded by the agent, honestly:** that standing authority is bounded by `.clinerules` §13.5 and §15.3. It authorises
proceeding to the next *eligible* package; it does not convert a blocked gate into an open one. Where a package's gate
has not passed, the correct act remains **to report the gate as unpassed**, not to proceed.

---

## §D — Effect on the architecture and reconciliation records

### D.1 What changed, and where

| Artefact | Change | Additive? |
|---|---|---|
| Architecture **V1.3.3** | approval overlay inserted at **line 17**; the `Status`, `Evidence status` and `Implementation` lines of the document are **preserved verbatim** as the pre-approval state | **yes** — no design line rewritten |
| Architecture **V1.3.2** and earlier | untouched | n/a |
| PO Review **Matrix §5.1** | new subsection: `Q-P` **RESOLVED**, part by part, with the part it does not answer | **yes** — the §5 row is preserved |
| PO Review **Matrix §8** | one amendment note under the heading, pointing at §5.1/§9 | **yes** |
| PO Review **Matrix §9** | new: dated approval record, `GATE-ARC` verdict, what the approval does not mean, a documentation observation | **yes** |
| **This record** | `POB-28` | new file |
| VS-01 report | Addendum C: `GATE-ARC` PASS, `WPA-1` executed, remaining gates reassessed | **yes** — Addenda A and B preserved |
| Docs Index | two rows added (this record, the `WPA-1` report) | **yes** |

### D.2 The gate position after this record

| Gate | Before | After | Basis |
|---|---|---|---|
| `GATE-ARC` | **OPEN** — architecture awaiting approval; `Q-P` unanswered | **PASS** | Matrix §9.1 |
| `GATE-WPA1` (route inventory exists, complete, evidence-backed) | unmet | **PASS** | `WPA-1` report — 171 route definitions, 168 live operations, both artefacts agreeing |
| `GATE-TESTDB` | unmet — no dedicated test database | **UNMET — unchanged** | `.clinerules` §13.5; creating a database is an act requiring its own approval |
| `GATE-PROTECTED-FE` | unmet — no protected frontend verification harness | **UNMET — unchanged** | recorded in the VS-01 report and its Addendum C |
| `Q-A` / `Q-O` / `Q-S` | open | **OPEN — unchanged** | §B.2 |
| `Q-P`(c) | open | **open, re-registered** as `R-P28-1` | §E |

**Why `GATE-TESTDB` cannot be closed by this authorisation.** Closing it requires creating a database and a
least-privilege role — a data act. The instruction authorises `WPA-1` only, and `.clinerules` §13.5 forbids creating a
test database without an explicit, reviewed plan and its own approval. The correct report is therefore "unmet", not
"closed by implication".

---

## §E — Residuals and open items

| ID | Item | Owner | State |
|---|---|---|---|
| `R-P28-1` | **Ambiguous mobile** (`Q-P`(c)): two accounts on one handset. Which identifier disambiguates at sign-in — staff username, staff code, email, or an explicit account chooser after the OTP? | Product Owner | **OPEN** — one ruling needed before `WPA-13` |
| `R-P28-2` | **Enrolment mechanism** for `D-P28-6`: who enrols an existing account (the account holder, an org admin, or a platform admin), through which route, and in what order the login flow degrades while an account is un-enrolled | Product Owner + `WPA-13` design | **OPEN** |
| `R-P28-3` | **The 1,720 accounts** of 1,749 with no usable mobile (VS-01 Addendum B). Under `D-P28-6` they cannot sign in to the new flow; nothing in this record changes their data | Product Owner | **OPEN — data act, needs separate approval** |
| `R-P28-4` | **`WPA-1` findings** — **27** authenticated routes decide no capability (7 `A-DOC` documented + **20 deficient**, `A!`), and **all 20 deficiencies are reads**; no capability is granted to no role — `queue.display.manage` is held by no role *by name* but is satisfied through the `queue.*` wildcard (`permissions.py:241–245`, report §E.3) | `WPA-1` report §F (`F-5`, `F-7`, `F-8`) | **OPEN — reported, not fixed** (fixing is `WPA-2`+). *This row's counts were corrected when the inventory completed: the earlier `28 … 21` figures and the "capability no role holds" clause were written before the 171 rows were fully classified.* |
| `R-P28-5` | **`Q-O`** — is email an optional profile field once it is not an authenticator (`D-P28-5`)? | Product Owner | **OPEN** — unchanged from the matrix |
| `R-P28-6` | Matrix **§6 trailing fragment** and the stray control-character line before `## 1. Purpose and method` | Agent, on instruction | **OPEN — reported only** (Matrix §9.3) |

---

## §F — Verification record

This record is a **documentation act**. Nothing here is a code change, so nothing here can be `TESTED` in the sense of
`.clinerules` §7. What was verified is that the recording acts happened and that the identifiers and citations resolve.

| Check | Method | Result |
|---|---|---|
| `POB-28` unused before allocation | recursive `docs/` search for the literal `POB-28` | only this task's own two citations; **identifier valid** |
| Highest identifier in use | `docs/decisions/` listing | `POB-27` → **`POB-28` is next** |
| Approval recorded in the matrix | file read of §8, §9 | present at §8 (amendment note) and §9 (dated approval record) |
| Approval recorded on the architecture | file read of the document head | overlay present at line 17; the three pre-approval status lines **unchanged** |
| `Q-P` marked resolved, history preserved | file read of §5 and §5.1 | §5 row untouched; §5.1 records the resolution part by part |
| `GATE-ARC` verdict | Matrix §9.1 | **`PASS`**, criterion by criterion |
| Predecessor documents intact | directory listing of `docs/architecture/` | V1.0…V1.3.2 present, unmodified |
| `WPA-1` route count, static | decorator scan of `backend/` production modules | **171** route definitions |
| `WPA-1` route count, live | `GET /openapi.json` on the 8 running services (read-only) | **168** operations — exactly the 171 minus 2 hidden health probes and the aggregator root |
| Database touched? | none | **no statement, no DDL, no write** |

**What this record does not claim.** It does not claim the design works, that any `WPA` package is built, that the
1,720 accounts can sign in, or that `GATE-TESTDB`/`GATE-PROTECTED-FE` are any closer to passing than they were this
morning.

---

## §G — Governance and skill compliance

**Domains routed** (`.clinerules` §4): *Documentation — reading project docs, writing reports, doc placement* (→ §11,
§12, the Docs Index, the migration manifest); *Authentication, login, sessions, RBAC* (→ Business Rules §7–8,
`common/permissions.py`, `common/auth.py`, M2 security report); *Multi-tenant data, org/branch isolation* (→
`saas-multitenant-data.md` as adapted, `common/auth.py` scope checks).

**Skills:** **none installed** (`.clinerules` §5 — verified: no `.clinerules/skills/`, `.claude/skills/` or repo
`skills/`). No skill was used, and none is claimed. The governance documents listed above were applied directly.

**Non-negotiables honoured:** no secret, token, key or credential is quoted anywhere in this record (§3, §12); no
application code, schema, data, migration or seed was changed (§3, §13.5); no audit row was deleted or rewritten; no
capability is claimed that was not measured (§7); the fail-closed 404 convention was recorded, not altered.

**Tests:** none applicable — no code changed. Validation performed: static identifier and citation checks, file reads,
and one **read-only** live schema probe (`.clinerules` §13.3 route, no credential quoted).

**Deviations, recorded rather than hidden:**

1. **Register entry created as a standalone dated record**, not appended to the 10 December baseline's Part B. Reason:
   Part B is a verbatim reproduction and Part A is the notice of that single act; appending would destroy the property
   that makes the baseline citable. `POB-27` set the same precedent. (§A.3)
2. **`Q-P`(c) is not claimed resolved.** The seven approved points do not answer it. (§B.2, §E `R-P28-1`)
3. **Two cosmetic defects in the matrix are reported, not repaired** — repairing narration was not an authorised act.
   (§E `R-P28-6`)
4. **`GATE-TESTDB` and `GATE-PROTECTED-FE` remain unmet** and are reported as unmet. (§D.2)

**Owner documents respected:** no file in the `.clinerules` §11 read-only list was modified, moved or renamed.




