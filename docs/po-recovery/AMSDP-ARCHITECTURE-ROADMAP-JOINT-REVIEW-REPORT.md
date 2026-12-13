# AMSDP — Joint Consistency Review: Architecture V1.1 × Cline Implementation Roadmap × PO Decision Records

**Status:** `ISSUED — AWAITING PO REVIEW`. This is a **review**, not an approval, not an implementation report,
and not a decision. It resolves no policy.

**Written:** December 2026. The repository revision inspected is `HEAD = 4e1efe1` (`hackathon-mvp`, in sync with
`origin/hackathon-mvp`; HEAD commit dated 2026-12-10). Every line number in this report is pinned to that revision.

**Documents reviewed (both, in full):**

| # | Document | Role in this review | Status of that document, as it states itself |
|---|---|---|---|
| D1 | `docs/architecture/AMSDP_RBAC_Multi_Tenancy_and_Self_Service_Onboarding_Architecture_V1.1.md` (2,218 lines) | The architecture under review | `REVISED · AWAITING PO APPROVAL OF THE ARCHITECTURE`. **Not `ACCEPTED`** (§A.0, line 24) |
| D2 | `docs/chatgpt/AMSDP-Cline-Implementation-Roadmap-PREPARATION-ONLY.md` (378 lines) | The roadmap under review | `PREPARATION-ONLY`; "not a coding prompt"; authorizes nothing (§1, line 13) |

**Scope of the review.** Three questions only: (a) does each document say what the Product Owner has actually
decided; (b) do the two documents agree with each other and with themselves; (c) is the work genuinely sequenced,
gated and safe to start **when** the PO authorizes it.

**What was not done.** No file other than this report was created or modified. No application code, test, build,
migration, seed, database query, HTTP request, container, deployment, secret read, or Git write was performed.
No policy was decided. §12 states the limits of what this method can establish.

---

## 1. Executive assessment

**1.1 Verdict in one paragraph.** Architecture V1.1 is a rigorous, unusually honest document: it separates
`APPROVED` from `ACCEPTED`, discloses the residual gap in its own `D-8` rule (§G.7, lines 885–917), refuses to
claim `TESTED`/`VERIFIED` anywhere (§A.3, lines 99–108), and pins every finding to `path:line`. It is **not,
however, ready for approval as it stands**, and the reason is not the quality of its analysis — it is that
(i) two of its own sections contradict the rulings it records, (ii) at least five Product Owner role/hierarchy
rules relayed for this programme (floors, Floor Assistant, Doctor Assistant distinctness, effective-dated role
change with retained history, branch-scoped receptionist) have **no design, no package and no acceptance criterion
anywhere in it**, and (iii) its stated package order is not executable as written — a migration owned by `WPA-7` is
claimed by the earlier `WPA-5` — while one security-relevant denial in its provisioning flow is promised as audited but
**cannot be recorded** by the transaction it specifies. Separately, the roadmap is **materially out of date against
the recovery work it depends on**: its Task 0 still demands verbatim wording for seven decision IDs that
`AMSDP-PO-RESTORE-01` recorded as `NOT FOUND` and that the Product Owner has since declared never allocated, and
it carries none of the 25–26 November decision reconciliations (PO-05 / MP-04 / MP-26 / MP-47) that the rest of the
programme already treats as settled.

**1.2 The five findings the Product Owner should read first.**

1. **The two documents disagree about what "deferred" means, and both are wrong about something already done.**
   Architecture §S lists *"Staged rename of `super_admin` (R-1/R-2/R-3)"* as deferred (line 1835) while §W.1 records
   `D-7` — the same rename — as `APPROVED` and assigns it to `WPA-6` (lines 1982, 1911). §S also lists
   *"Voice-pack / announcement configuration … untouched"* (line 1841) although MP-04 was re-opened in full
   administration-UI scope by the Product Owner on 26 November 2026 and MP-23/MP-04 shipped as an implementation
   report. See **JR-01**, **JR-02**.
2. **Five PO role rules are simply not in the architecture.** The roadmap states, as selected PO direction, a
   *floor* level in the hierarchy (line 75), Floor Assistants assigned branch+floor (line 95), Doctor Assistants
   assigned to a specific doctor (line 96), scheduled effective-dated role changes with retained history
   (lines 99–100), and branch-assigned receptionists (line 94). Architecture V1.1 has **no floor object, no floor
   or room table, no `effective_from`/`effective_to`, no role-history table, no scheduling mechanism**, one
   undifferentiated `assistant` role, and an **optional** `branch_id` on membership. `AMSDP_Business_Rules_V1.0.md`
   — an owner-controlled document — also defines no floor level (lines 171–183) and defines the Assistant role as
   doctor-assigned only (lines 259–266). See **JR-10** … **JR-13**, and PO decisions **PD-1** … **PD-3** and **PD-8**.
3. **The roadmap forbids what the Product Owner has already granted, in writing, standing authority to do.** Its
   §3 says *"Do not deploy, publish, push, merge, commit…"* (line 55), *"Do not run database writes or migrations in
   any environment"* (line 54) and *"Do not commit unless the PO explicitly authorizes a specific commit"* (line 62).
   `.clinerules` **§14** (owner-confirmed 2026-11-30) grants standing commit/push authority and **§15**
   (owner-confirmed 2026-12-06) grants standing routine development deployment authority. The roadmap is **dated
   10 December 2026** — later than both grants — yet reads as though neither exists. If it is followed literally it
   repeals two standing PO authorisations by implication; if it is not, its "standing safety boundaries" are not
   standing. Neither document may quietly override an owner decision (`.clinerules` §1). See **JR-06**, **JR-07**.
4. **A migration is assigned to the wrong package, which inverts the stated order.** §N.2 assigns `M-3` — the
   migration that carries `staff_users.token_version` **and** the verification-challenge table — to `WPA-7`
   (line 1589), while §U.2 gives `WPA-5` the scope "`M-3` (`token_version`)" (line 1910) and §B.3 orders `WPA-5`
   **before** `WPA-7`. Either `M-3` splits in two, or `WPA-5` is blocked on the package that follows it. See **JR-04**.
5. **The self-service provisioning transaction contains an unresolved contradiction about repeats.** §J.2 step 2
   refuses a second submission with `409 POLICY_ONE_MANAGED_ORG` (line 1239); §J.4 promises that the *same payload
   within 10 minutes* is an "idempotent replay of the created organisation" (line 1289); `WPA-8`'s acceptance
   criterion requires the replay (line 1958). After the first submission succeeds, the caller *is* the managed
   administrator, so step 2 fires before any replay logic — and no table or column in `M-1` … `M-9` stores the replay
   correlation. The transaction needs an explicit ordering rule and a replay store, or an honest removal of the
   replay promise. See **JR-03**.

**1.3 What is genuinely in good shape** (stated so the register is not read as a rejection):

- `D-1`, `D-2`, `D-3`, `D-4`, `D-6` are internally coherent, carried into schema (`M-1` … `M-9`), into packages
  (`WPA-3` … `WPA-8`) and into acceptance criteria (§V), and each closes a named inherited finding.
- The tenant-key discipline is preserved: `organization_id` remains the only tenant key (§G.1, lines 786–787);
  the membership is a join and adds no second tenant column.
- The fail-closed rules match `.clinerules` §3, including the subtle case of `403` for a revoked **own** session
  versus `404` for a foreign object (§G.3 `G-I4`, line 813; §W.1 `D-2`).
- The static facts this review could re-check still hold at `4e1efe1`: **168** route decorators, **23** Alembic
  revisions, `staff_users.organization_id` `NOT NULL` — the architecture's counts are not stale (§12.3).
- The `D-8` design reasons explicitly about why a frontend check fails, why an application `SELECT` is insufficient
  and why a partial unique index is race-free (§G.6, lines 866–873), and then states the residual identity limit
  instead of hiding it (§G.7, line 915).
- The roadmap's *discipline* is exemplary: it forbids inference, forbids reconstructing decisions, requires one
  package at a time, and never claims acceptance. Its **content** is stale; its behaviour is sound.

**1.4 The one thing that must not be misread.** Passing this review does not approve anything. Architecture V1.1
remains **unapproved**, the consolidated PO baseline remains **not finally ratified** (roadmap line 19), and the
`WPA-1` gate (roadmap lines 21, 180) is untouched. §13 is the stop statement.

---

## 2. Sources reviewed, and the authority order applied

**2.1 Authority order used** — identical to `.clinerules` §1 and to D1 §A.2 (lines 73–85), so that every conflict in
this report is attributed to the right instrument:

| Rank | Authority | Applied to |
|---|---|---|
| 1 | Verified runtime state at `4e1efe1` (`.clinerules` §7) | what the code does today |
| 2 | Product Owner decisions and approved business rules (`docs/decisions/`, `docs/product/`, audit amendments) | business behaviour, scope, deferrals |
| 3 | `.clinerules` (§3 non-negotiables, §11 placement, §12 reading, §13 database, §14 publication, §15 deployment) and governance records | process, safety, documentation obligations |
| 4 | Approved target specifications (`docs/architecture/saas/AMSDP_Identity_and_Access_Management_Specification_V1.0.md`, the ADR set) | approved design intent |
| 5 | D1 Architecture V1.1 | the design under review |
| 6 | D2 Roadmap | proposed sequence and operating protocol |
| 7 | Current code and implementation reports | evidence only; never a policy source |

**2.2 Sources opened for this review.**

| Source | What it was used for | Extent read |
|---|---|---|
| `docs/architecture/AMSDP_RBAC_…_Architecture_V1.1.md` | the architecture under review | §A, §B, §G, §J, §S, §N.2/§N.3, §U.2, §V, §W.1/§W.3 in full; §E, §K, §Q, §R, §H by targeted search with line anchors |
| `docs/chatgpt/AMSDP-Cline-Implementation-Roadmap-PREPARATION-ONLY.md` | the roadmap under review | **all 378 lines** |
| `docs/po-recovery/AMSDP-PO-RESTORE-01-REPORT.md` | verdicts on the 14 requested decision IDs | register (lines 15–35), method and limits (lines 61–99) |
| `docs/decisions/AMSDP_Owner_Decisions_25_November_2026_V1.0.md`, `…_26_November_2026_V1.0.md`, `…_2_December_2026_V1.0.md` | PO-05, MP-04, MP-26, MP-47, supersession | targeted sections |
| `docs/product/AMSDP_Business_Rules_V1.0.md` | org types, hierarchy, roles §7.2–§7.5, chamber usability, configuration governance | lines 76, 134–136, 165–195, 240–272, 344–356 + targeted search |
| `docs/architecture/saas/AMSDP_Identity_and_Access_Management_Specification_V1.0.md` | IAM §3.1 (patients are not principals), §7.2, §7.6, §8.3 | targeted search |
| `docs/implementation/AMSDP_MP-23_MP-04_Implementation_Report_V1.1.md` | whether voice-pack administration is still "untouched" | header and authority block |
| `docs/governance/AMSDP_Docs_Index_V1.0.md` | registration of both documents; Revision 169; the `chatgpt/` open item O-7 | targeted search (lines 82, 192–193, 345, 1234–1235, 6969, 9042–9045) |
| `docs/audit/AMSDP_Master_Programme_Reconciliation_Audit_V1.0.md`, `docs/plan/AMSDP_Remaining_Work_Implementation_Plan_V1.0.md`, `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` | cross-evidence for decision state and register entries | targeted search |
| `backend/` tree (read-only) | re-verifying the architecture's static counts | scripted count: 168 routes, 23 revisions |

**2.3 Facts this review treats as settled and does not re-open** (recorded so the PO does not have to restate them):

- `PO-04`, `PO-05` (verified, and conflicted in part), `PO-06`, `PO-10`, `PO-11`, `PO-12`, `PO-13` are
  **recovered with their governing source** (`AMSDP-PO-RESTORE-01-REPORT.md`, lines 20–26).
- `PO-14`, `PO-15`, `PO-16`, `PO-17`, `PO-21`, `PO-23`, `PO-25` are `NOT FOUND` (same report, lines 27–33), and its
  Finding 1 records that the `PO-nn` namespace ends at `PO-13` across the tree, all refs and 702 commits (line 35).
  The Product Owner has since declared those IDs **never allocated**. This review applies that declaration: it
  **does not backfill, reconstruct or infer any of them**, and it treats any instruction to recover them as
  satisfied-and-closed rather than open.
- **PO-05 (25 Nov 2026) deferred MP-04 and MP-26. The 26 November 2026 decision superseded PO-05 for MP-04 only**,
  re-opening it as an approved administration-UI work package; **MP-26 remains deferred**. This is a narrow,
  resolved supersession — not a live conflict. Voice-pack **upload** is a separate work package (MP-47) and is
  **not** authorized by the MP-04 decision.
- A `NOT FOUND` verdict means "not present in the repository, its history, its tooling state or the host of
  record" — it is not a statement that the Product Owner never decided anything (PO-RESTORE-01, line 80). The
  never-allocated declaration is the Product Owner's; this review cites it as the PO's and does not present it as
  this review's inference.
- Neither document under review is `ACCEPTED`; `D1` is explicitly "awaiting PO approval of the architecture"
  (line 24) and `D2` explicitly withholds authorization (lines 13, 364–378).

---

## 3. Product Owner decision reconciliation

This section answers one question only: **for every PO decision this programme depends on, do both documents
correctly reflect it?** It does not re-decide anything.

**3.1 The recovery state of the `PO-nn` register (source of record: `AMSDP-PO-RESTORE-01-REPORT.md`).**

| ID | Recovery verdict | Architecture V1.1 | Roadmap | Finding |
|---|---|---|---|---|
| PO-04 | `VERIFIED` (25 Nov §2.3) | not cited | not cited; **absent from its "missing" list** (line 18) | JR-17 |
| PO-05 | `VERIFIED`, `CONFLICTED` in part — superseded 26 Nov **for MP-04 only** | **not mentioned anywhere** | **not mentioned anywhere** | JR-02, JR-18 |
| PO-06 | `VERIFIED` (25 Nov §2.5) | not cited | absent from its "missing" list | JR-17 |
| PO-10 … PO-13 | `VERIFIED` (25 Nov §2.9–§2.11; audit Amendment A-2 §15.1) | not cited | folded into the "PO-10–17" range as **missing** (line 18), which is wrong | JR-17 |
| PO-14 … PO-17, PO-21, PO-23, PO-25 | `NOT FOUND`; **PO declares never allocated** | correctly absent — nothing invented | **still lists them as unrecovered and demands verbatim wording for each** (lines 18, 115, 122) | JR-17 |
| MP-04 | re-opened 26 Nov (Option B, full W3 admin UI); implementation report V1.1 issued | **contradicted**: §S line 1841 calls voice-pack configuration "untouched" and defers it | not mentioned | JR-02 |
| MP-26 | stays deferred under PO-05 | not mentioned | not mentioned | JR-02, JR-18 |
| MP-47 | browser voice-pack upload is a **separate** package, not authorized by MP-04 | not mentioned | not mentioned | JR-02, JR-18 |

**3.2 The roadmap's Task 0 is now unsatisfiable as written.** Task 0's acceptance evidence requires *"verbatim
wording and recorded outcome for each missing ID"* (line 122) while its own stop condition forbids inference
(line 128) and §3 line 59 forbids inventing decisions. For seven IDs that were never allocated, that criterion can
only be met by fabrication. Task 0 must be closed by the PO as **"no record exists; IDs never allocated"** — a fact,
not a recovery — and its acceptance criteria rewritten to record that outcome. Until it is, the roadmap's own
sequential gate (Task 1, line 132) is blocked behind an impossible task and the "current stop instruction"
(lines 364–378) is anchored to it.

**3.3 The eight `D-1` … `D-8` rulings have no decision-of-record outside the document that consumes them.**
`D1` §W.1 records all eight as `APPROVED` (table around line 1983), §B.4 summarises them (lines 234–243), and
`docs/governance/AMSDP_Docs_Index_V1.0.md` Revision 169 relays the same statement (lines 9042–9045). No file under
`docs/decisions/` records them; there is no `PO-` identifier for any of the eight; the only other trace is the
publication commit `700b506` ("record D-1..D-8 as approved"). Under the authority order of §2.1 a deliverable is not
evidence of its own governing approval, so this review records the rulings as **asserted and relayed, not
independently verified** — and equally does not describe them as unapproved. Two further problems attach:

- **Identifier collision.** A different set of eight owner decisions, also labelled `D-1` … `D-8`, was issued on
  2026-12-04 for the scheduling multi-period work (`docs/governance/AMSDP_Docs_Index_V1.0.md` line 6969;
  `docs/implementation/AMSDP_Scheduling_P1_Multi_Period_Implementation_Report_V1.0.md` line 5). In one repository
  `D-8` now means both "scheduling multi-period decision 8" and "one managed organisation per person"; any future
  citation is ambiguous. See **JR-25**.
- **Sub-decision numbering compounds it.** The eight open sub-decisions (`D-5.1`, `D-5.2`, `D-6.1`, `D-7.1`,
  `D-7.2`, `D-8.1`, `D-8.2`, `I-2`) sit inside the same family, so a PO answer to "D-8.1" is unambiguous only while
  the reader holds Architecture V1.1 open.

---

**3.4 What the PO model says, and where each rule lands in the two documents.** The rules below are the PO direction
relayed to this review and restated in roadmap §5 (lines 87–104). The last column is this review's only judgement:
whether both documents give that rule a home.

| PO rule (roadmap line) | Architecture V1.1 | Roadmap | Verdict |
|---|---|---|---|
| Org Admin, Branch/Facility Admin, Receptionist, Floor Assistant, Doctor Assistant, Doctor, Patient; Platform Admin separate (91–96) | `org_admin`, `branch_admin`, `receptionist`, `assistant`, `doctor` exist (§E line 715; `permissions.py:53,72`); **no floor assistant, no doctor-assistant distinction, no patient principal** (`assistant` is one role; §S line 1839 defers patient login) | names all seven roles | **partially reflected** — JR-10, JR-11, JR-15 |
| Receptionist assigned to a specific branch (94) | membership `branch_id?` is **optional** (§G.1 line 779; §G.4 line 820); no rule makes it mandatory for receptionists | states it | **not enforced** — JR-13 |
| Floor Assistant = branch + floor, manages queues for doctors on that floor (95) | **no floor object at all**; no queue-scope rule | states it | **absent** — JR-10, JR-11 |
| Doctor Assistant = a specific doctor, at the relevant branch/floor (96) | `staff_doctor_assignments` exists (§G.4 line 827) — doctor scope only; floor not modelled | states it | **partially reflected** — JR-11 |
| One active operational role at a time (97) | `G-I1` one active membership per (person, organisation) (§G.3 line 810): stricter in one direction (one role per organisation), silent on simultaneity across organisations | states it | **needs a PO ruling** — PD-6 |
| Multiple staff may share a role (98) | no constraint prevents it; no statement asserts it | states it | **implicitly supported, unstated** — JR-13 |
| Administrators may schedule role/assignment changes for a future effective date; history retained (99–100) | **no `effective_from`/`effective_to`, no schedule table, no history table, no package, no acceptance criterion** | states it | **absent** — JR-12 |
| Operational access ≠ clinical record access (101) | capability grants are separate from role (§G.4); `G-I6` forbids a platform capability on a membership (§G.3 line 815) | states it | **supported in principle, no acceptance criterion** — JR-16 |
| Access scoped to explicit org/branch/floor/facility/doctor assignment (102) | org, branch and doctor scopes exist; **floor and facility scopes do not** | states it | **partially reflected** — JR-10, JR-11 |
| Org types: hospital, clinic, diagnostic centre, independent chamber (74) | `facility_type` is a column (`models.py:31–44`, cited at §C line 310) and a provisioning payload field (§J.2 line 1241); **no type model, no per-type rules** | states it | **partially reflected** — JR-14 |
| Hierarchy org → branch/facility → floor → room/chamber, levels optional (75) | branch exists; **no floor and no room object**. `AMSDP_Business_Rules_V1.0.md` defines Organization → Branch → Departments (optional) / Consultation rooms (optional) (lines 171–183) and requires that a single-location chamber not be forced into a multi-level structure (lines 351–352) — **it defines no floor level either** | states it | **absent from both** — JR-10, PD-1 |

---

## 4. Traceability matrix — PO rule → design → package → acceptance criterion

Roadmap Task 2 requires a *"PO-to-architecture traceability matrix"* (line 167). Neither document contains one, so
this section supplies the evidence that one would be built from — and shows exactly where the chain breaks.
`✔` = present and specific; `~` = present but partial or implicit; `✘` = absent.

| # | Rule / requirement | Design in D1 | Package in D1 §U.2 | Acceptance criterion in §V | Break |
|---|---|---|---|---|---|
| T1 | Platform identity plane, `platform_users`, separate secret (`D-3`) | ✔ §G.8 lines 919–951 | ✔ `WPA-6` line 1911 | ✔ line 1956 | `D-7.1`, `D-7.2`, `I-2` open; rename deferral stale (JR-01), predicate wording (JR-09) |
| T2 | Platform principal gets no clinical access (`D-2`) | ✔ §B.4 line 237; §K.2 support grant | ✔ `WPA-3` line 1908 | ✔ line 1956 | — |
| T3 | One managed organisation per person (`D-8`) | ✔ §G.6 lines 839–887 | ✔ `WPA-8` line 1913 | ✔ line 1958 | `D-8.1`, `D-8.2` open; replay overlay (JR-03); `409` denial audit not recordable as specified (JR-08) |
| T4 | Membership model; role from membership (`D-4`) | ✔ §G.1–§G.5 | ✔ `WPA-4` line 1909 | ✔ | backfill approval `B-5` outstanding |
| T5 | Verified e-mail/mobile login (`D-5`) | ✔ §I.6 (§A.0 line 39) | ✔ `WPA-7` line 1912 | ✔ | `D-5.1`, `D-5.2` open; `M-3` mis-assigned (JR-04) |
| T6 | Session freshness and revocation (`D-6`) | ✔ §H.5; `M-8` | ✔ `WPA-5` line 1910 | ✔ | `D-6.1` open |
| T7 | Rename `super_admin` → AMSDP Admin (`D-7`) | ~ §K.5 lines 1425–1444 | ✔ `WPA-6` | ✔ | §S line 1835 still calls it deferred (JR-01); naming (JR-25) |
| T8 | Self-service provisioning, atomic + concurrency (`D-8`) | ✔ §J.1–§J.5 | ✔ `WPA-8` | ✔ | repeat-submission contradiction (JR-03) |
| T9 | `org.create` removed from `org_admin` (`D-1`) | ✔ §J.1 line 1224 | ✔ `WPA-3` | ✔ line 1779 | — |
| T10 | Tenant key stays `organization_id` only (`.clinerules` §3) | ✔ §G.1 line 786 | ✔ `WPA-4` | ✔ | — |
| T11 | Cross-tenant fails closed with `404` (`.clinerules` §3) | ✔ `G-I4` line 813 distinguishes 403-for-own-session from 404-for-foreign-object | ✔ `WPA-11` line 1916 | ✔ | — |
| T12 | Append-only audit; denials recorded | ✔ audit inside the provisioning transaction (§J.2 line 1247) | ✔ `WPA-3`, `WPA-8` | ✔ | denial audit after rollback unspecified (JR-08) |
| T13 | Protected owner files (§T lines 1845–1860) | ✔ §T | ✔ `WPA-10` | ~ | `B-3`, `B-4` approvals outstanding |
| T14 | Route inventory first (`WPA-1`) | ✔ §C.1 | ✔ line 1905 | ✔ | roadmap Task 3 agrees (178–198) — **no conflict** |
| T15 | Test database before any test execution (`B-1`, `P-1`…`P-6`) | ✔ §Q.1 lines 1732–1737 | ✔ `WPA-12` line 1906 | ✔ | roadmap forbids migrations outright (JR-07) |
| T16 | Verification channel (`B-2`) | ~ §I.5; adapter only | ✔ `WPA-13` line 1917 | ✔ | provider unchosen (PD-5) |
| T17 | **Receptionist branch-scoped** (roadmap 94) | ✘ | ✘ | ✘ | **JR-13** |
| T18 | **Floor level in the hierarchy** (roadmap 75) | ✘ | ✘ | ✘ | **JR-10** |
| T19 | **Floor Assistant scope** (roadmap 95) | ✘ — no floor, no distinct role | ✘ | ✘ | **JR-10, JR-11** |
| T20 | **Doctor Assistant distinct from Floor Assistant** (roadmap 96) | ~ doctor assignment only | ✘ | ✘ | **JR-11** |
| T21 | **Effective-dated role change + retained history** (roadmap 99–100) | ✘ | ✘ | ✘ | **JR-12** |
| T22 | **Operational ≠ clinical record access** (roadmap 101) | ~ structurally true, not asserted | ✘ | ✘ | **JR-16** |
| T23 | **Org types and optional levels** (roadmap 74–75) | ~ a column and a payload field | ✘ | ✘ | **JR-14** |
| T24 | **Patient as a role with an account** (PO model) | ✘ deferred — §S line 1839; IAM §3.1 says a patient is "explicitly **not** a principal" (`OWNER-APPROVED`) | ✘ | ✘ | **JR-15 / PD-4** |
| T25 | Roadmap's own foundation package list (Tasks 4–5, lines 227–236) | not mapped to `WPA-1`…`WPA-13` | — | — | **JR-23** |

**4.1 What the matrix proves.** The chain PO-rule → design → migration → package → acceptance criterion is complete
and specific for `D-1`, `D-2`, `D-3`, `D-4`, `D-6` and for the `WPA-1` / `WPA-12` gates. It is **broken** on all eight
rows T17–T24, and all eight belong to one family: every one of them depends on the floor level, on effective dating, on
mandatory branch scoping, or on a patient account. One family suggests a single root cause: the architecture was
designed from the inherited `MT-01`…`MT-12` tenancy findings and the IAM specification, and the **operational role model
was not carried across from the PO direction**. That is a scope-completeness defect, not an analysis error — which is
why its remedy is a PO decision plus an architecture extension, not a rewrite.

---

## 5. Internal contradiction register (JR-01 … JR-09)

These are contradictions **inside one document** or **between the two documents under review**. None of them
requires a policy decision to state; each requires a correction before the document can be relied on.

**JR-01 — `super_admin` rename: deferred in §S, approved and assigned in §W.1.**
`D1` §S "deferred" list calls *"Staged rename of `super_admin` (R-1/R-2/R-3)"* deferred (line 1835). `D1` §W.1 records
`D-7` as `APPROVED` — *"Rename `super_admin` → AMSDP Admin (`amsdp_admin`) in the three reversible stages of §K.5"*
(line 1982) — and assigns it to `WPA-6` with `M-9a` (line 1911); §B.3 places `WPA-6` in the active sequence (line 220).
The deferral row cannot be current. Classification: **editorial correction of a stale deferral list** — the approval
and the package assignment are the later and more specific statements. Priority: **must fix before `WPA-6`**.

**JR-02 — Voice-pack configuration: "untouched" in §S, re-opened by the PO six weeks earlier.**
`D1` §S lists *"Voice-pack / announcement configuration"* as untouched and out of scope (line 1841). The Product
Owner's 26 November 2026 decision superseded `PO-05` **for MP-04 only** and re-opened MP-04 as an approved
administration-UI work package, which is now implemented and reported
(`docs/implementation/AMSDP_MP-23_MP-04_Implementation_Report_V1.1.md`). Neither the supersession nor the
implementation is mentioned anywhere in `D1` or in `D2`. Two distinct errors: (a) a stale scope statement in a
deliverable; (b) a PO decision that neither document records. Classification: (a) **editorial**, (b) **existing PO
decision not reflected**. Priority: **high** — it is a statement about what has already been built.

**JR-03 — Self-service provisioning: one-organisation policy vs 10-minute idempotent replay.**
The sequence in §J.2 refuses a returning caller at step 2 with `409 POLICY_ONE_MANAGED_ORG` (line 1239). §J.4 then
promises that the *same payload within 10 minutes* is treated as *"an idempotent replay of the created organisation"*
(line 1289), and `WPA-8`'s acceptance criterion makes that replay a test obligation (line 1958). After a successful
first submission the caller **is** the managed administrator, so `D-8` step 2 fires first and the replay branch is
unreachable as written; and no table or column in `M-1`…`M-9` (§N.2) stores a replay correlation, so the promise is
also unimplementable as specified. Additionally, §J.4's replay is stated for the *organisation creation* response yet
the `D-8` index is described as enforcing uniqueness on a **verified mobile/e-mail** (§G.6 line 866), so the replay key
and the uniqueness key are not stated to be the same thing. Classification: **proposed technical solution required**
(a replay store plus an explicit ordering rule), with one **new PO decision**: whether a repeat submission by the same
person is *refused* or *replayed*. Priority: **high** — it changes either a schema object or a stated acceptance
criterion.

**JR-04 — `M-3` is assigned to `WPA-7` while `WPA-5` claims it and is ordered earlier.**
§N.2 assigns `M-3` to `WPA-7` (line 1589); the same row describes `M-3` as carrying `staff_users.token_version` **and**
the verification-challenge table. §U.2 gives `WPA-5` the scope *"`M-3` (`token_version`)"* (line 1910) and §B.3 orders
`WPA-5` before `WPA-7` (and `WPA-5` is the `D-6` session package, which cannot depend on the `D-5`-era migration).
Either `M-3` splits into two migrations (a `token_version` migration owned by `WPA-5`, a challenge-table migration
owned by `WPA-7`), or `WPA-5` is blocked on the package that follows it. Classification: **proposed technical
solution** — split `M-3`; no PO decision needed. Priority: **high** — the package order is not executable as written.

**JR-05 — the `Blocked by` column and `B-8`: a finding withdrawn, and the narrow point that remains.**
This review initially read *"Blocked by: — (decisions approved)"* on `WPA-5` and `WPA-8` (lines 1910, 1913) as
contradicting the eight open sub-decisions of §W.1 (lines 1990–1997). **It is not a contradiction, and the finding is
withdrawn.** §W.3 `B-8` states the relationship explicitly (line 2046): *"a ruling on each before the dependent package
is accepted — a safe default may be implemented before that."* The document is internally consistent, and `WPA-6`'s
"`R-2` data-move approval" (line 1911) shows the column does carry real blockers. What remains is narrower and purely
editorial: the column mixes two different kinds of gate — *authorisation to implement* and *eligibility for
acceptance* — so a reader can conclude `WPA-5`/`WPA-8` are acceptance-clean when four of the eight sub-decisions
(`D-6.1`, `D-8.1`, `D-8.2` and `I-2`) bear directly on them. Suggested wording: "Blocked by: —; acceptance gated by
`D-6.1` (`B-8`)". Classification: **editorial**. Priority: **low** — it misleads a reader, not a decision.

**JR-06 — the roadmap's Git and deployment boundaries repeal standing PO authority by implication.**
Roadmap §3 (lines 55, 62–64) forbids commit, push and deploy unless the PO authorises *that specific act*, and states
the boundaries apply *"unless a later, explicit, task-specific PO authorization says otherwise"*. `.clinerules` §14
(owner-confirmed **2026-11-30**) is a standing, act-general grant of commit/push authority, and `.clinerules` §15
(owner-confirmed **2026-12-06**) is a standing grant of routine deployment authority; both were granted **before** the
roadmap's 10 December 2026 date, and §15 was recorded in `.clinerules` precisely because *"that is the sole persistent
agent-instruction file — no second instruction file exists for it."* The roadmap therefore either (a) silently narrows
two owner decisions, which `.clinerules` §1 forbids, or (b) is describing a stricter regime that its author did not
intend and cannot apply, since it is contradicted by the file it is subordinate to. Classification: **existing PO
decision not reflected**. Proposed correction: restate the roadmap's §3 Git/deployment lines as *"subject to the
standing authority in `.clinerules` §14 and §15, and to every act §15.3 still reserves to the PO"*. Priority: **high**
— a stale prohibition is how a legitimate publication becomes a governance breach, and vice versa.

**JR-07 — the roadmap's flat prohibition on migrations contradicts the architecture's migration plan and §13.5.**
Roadmap §3 line 54 states *"Do not run database writes or migrations in any environment."* Architecture V1.1's whole
programme is nine migrations (`M-1` … `M-9a`, §N.2) executed inside named packages, and `.clinerules` §13.5 permits
database acts behind *"an explicit, reviewed plan and owner approval"* — the mechanism the architecture already uses
(`B-1`, `B-5`, `B-6`). The roadmap's sentence is absolute where the policy is conditional. Classification:
**editorial** — the stricter-rule clause (roadmap line 66) resolves it in favour of §13.5 and the approved plan, but
only for a reader who finds that clause. Priority: **medium**.

**JR-08 — a `409` denial is promised as audited, but the specified transaction has no audit write on the refusal path.**
§J.4 states that a second managed organisation is *"denied with `409`, audited"* (line 1285) and `G-M5` repeats that it
is *"refused with `409` and an audit event; it is **not** a silent ignore"* (line 883). The specified sequence writes
audit at steps 7–8 **after** the insert (lines 1247–1248), and step 2's refusal precedes them; §J.2 also states that
*"failure at any step rolls back the whole transaction"* (line 1259), so an audit row written on the refusal path inside
that transaction would be rolled back with it. As written, the most security-relevant denial in the onboarding flow is
the one event the transaction cannot record — against `.clinerules` §3, *"Denials are recorded (audited), never
silently swallowed."* Classification: **proposed technical solution** — write the refusal audit in its own
transaction (or after rollback) before returning `409`, and add it to `WPA-8`'s acceptance criteria, which currently
test the `409` but not its audit trail (line 1958). No PO decision needed. Priority: **high**.

**JR-09 — the one-managed-organisation index is written with two different predicates and presented as final.**
§G.6 gives the index as `WHERE status = 'active' AND role IN ('org_admin', 'amsdp_admin')` (lines 858–861) and annotates
it *"Exact role tokens settle in `WPA-6` with §K.5's rename; the predicate shape does not change"* (line 864). §N.2
gives the same index as `WHERE status='active' AND role IN ('super_admin','org_admin')` (line 1595), and `M-9a`
(line 1596) is the step that migrates one predicate to the other. So the two predicates are *both* correct at different
moments — but neither section says which moment applies to which, and the "predicate shape does not change" reassurance
is about the shape while the **role list is part of the predicate**. Two consequences: (i) `D-8.1` — whether
`branch_admin` counts as managed — is still open (line 1990), yet §G.6 presents its predicate as the definition of the
rule; (ii) a reader implementing `M-9` from §G.6 alone would create an index naming a role that does not exist yet.
Classification: **editorial** (state "`M-9` creates the predicate with the current tokens; `M-9a` migrates it; §G.6 shows
the post-`M-9a` predicate") plus **one open PO decision** (`D-8.1`). Priority: **medium** — the `M-9a` design already
anticipates the migration, so the risk is to a reader, not to the schema.

---

## 6. Missing, weakened or mis-stated requirements (JR-10 … JR-18)

Every item here is a **selected PO direction** (roadmap §5, lines 91–102) or a recorded PO model fact that does **not**
reach the architecture. None is a defect of analysis; each is a gap between what the PO has said and what the design
has room for. Where a gap needs a decision, it is listed once in §10 with a `PD-n` id — never twice.

**JR-10 — the floor level does not exist in the data model, and the business rules do not define it either.**
Roadmap line 75 requires the hierarchy *"organization, branch/facility, floor and room/chamber … with floors/rooms
optional"*. Architecture V1.1 models `organizations` → `branches` → staff/doctor assignments, and nothing below a
branch: there is no floor entity, no room/chamber entity, no hierarchical depth, and no optionality statement (§C,
§G.1, §G.4, §N.2 — `M-1`…`M-9a` add no such table). The constraint is not the architecture's alone:
`AMSDP_Business_Rules_V1.0.md` (an owner-controlled document) defines *"Organization → Branch → Departments (optional)
/ Consultation rooms (optional)"* (lines 171–183) and never mentions a floor, while separately requiring that a
single-location chamber not be forced into a multi-level structure (lines 351–352). So the roadmap's four-level model and
the business rules' three-level model disagree, and the architecture matches neither exactly. Classification:
**new PO decision required** (`PD-1`). Priority: **critical for scope authenticity** — every role scope below depends
on this level existing.

**JR-11 — Floor Assistant and Doctor Assistant are two roles in the PO model and one role in the system.**
Roadmap lines 95–96 assign Floor Assistants to a *branch and floor* with responsibility for queues of doctors on that
floor, and Doctor Assistants to a *specific doctor* at the relevant branch/floor. Architecture V1.1 has a single
`assistant` role (§E line 715; `common/permissions.py:72`) and a `staff_doctor_assignments` join (§G.4 line 827) — so
doctor-assistant scoping is representable and floor-assistant scoping is not. There is no capability difference, no
queue-scope rule, and no acceptance criterion distinguishing the two. Since the queue is where these roles actually
operate, the gap is not cosmetic. Classification: **new PO decision required** (`PD-2`) plus an architecture extension.
Priority: **high**.

**JR-12 — scheduled, effective-dated role changes with retained history have no representation at all.**
Roadmap lines 99–100 require *"Authorized administrators may schedule role/assignment changes for a specified effective
date and time"* and *"At the effective time, the old assignment ends and the new assignment begins; history is
retained."* Architecture V1.1's membership carries `status` and grant/revoke attribution (§G.8 line 926) — a *current
state*, with no `effective_from`/`effective_to`, no pending/scheduled state, no scheduler, no history table, and no
package that would build one (`WPA-4` scope, line 1909, is the whole membership build and contains none of this). What
exists is append-only audit (`G-M3`, line 881 — a membership is never deleted, revocation is a status change), which
gives *event history* but not *effective-dated state*, and cannot answer "who was the branch administrator on
12 March". Classification: **new PO decision required** (`PD-3`) — the PO must say whether effective dating is in MVP
scope or whether a recorded reassignment is sufficient for now. Priority: **high** if it is in scope; the architecture
must say so either way.

---

**JR-13 — receptionist branch scope is optional in the schema and mandatory in the PO model.**
Roadmap line 94: *"Receptionists are assigned to a specific branch."* Architecture V1.1 makes `branch_id` **nullable**
on the membership (§G.1 line 779; §G.4 line 820) and provides no rule, invariant or acceptance criterion requiring it
for receptionists — so a receptionist with no branch is a valid row today and would remain valid after `WPA-4`. The
optionality may be deliberate (an organisation-level receptionist), but the PO has not said so, and the design does not
ask. Separately, roadmap line 98 (*"Multiple staff members may share the same role"*) is satisfied only by absence of a
constraint (`G-I1` restricts per person, not per role) and is asserted nowhere. Classification: **new PO decision
required** (`PD-8`) for the branch obligation; the shared-role statement is **editorial** (state it). Priority:
**medium**.

**JR-14 — organisation types and hierarchy optionality are one column and one payload field, not a model.**
Roadmap lines 74–75 name four organisation types and require the hierarchy levels to be optional per type.
Architecture V1.1 carries `facility_type` as a column (`models.py:31–44`, cited §C line 310) and accepts `facility_type`
in the provisioning payload (§J.2 line 1241), but derives no behaviour from it: no per-type validation, no statement of
which levels exist for a diagnostic centre versus an independent chamber, and no acceptance criterion. `D-8.2` decides
*identity* proofing, not org typing. Classification: **new PO decision required** (`PD-1`, jointly with the floor
question — the same decision fixes both) plus an architecture statement. Priority: **medium**.

**JR-15 — "Patient" appears in the PO role list and is explicitly not a principal in the approved IAM specification.**
Roadmap line 91–96 lists *Patient* among the roles the product must support at staff level, while IAM §3.1
(`OWNER-APPROVED`) states a patient is *"explicitly **not** a principal"*, and Architecture V1.1 defers *"Patient portal /
patient login"* for exactly that reason (§S line 1839). This is the one place where the roadmap appears to ask for
something an owner-approved specification forbids. Two readings are possible — the roadmap means "the product has
patient records", or it means "a patient can sign in" — and the two have very different scope. Classification: **new
PO decision required** (`PD-4`), and until it is taken neither document may change. Priority: **high** — silence here
invites an agent to build a patient principal, which the IAM specification forbids.

**JR-16 — "operational access is not clinical access" is structurally true and nowhere tested.**
Roadmap line 101 states the rule. Architecture V1.1's capability model keeps operational grants separate from clinical
ones and `G-I6` forbids a platform capability on a membership (§G.3 line 815), so the rule holds *by construction* — but
no package acceptance criterion in §V asserts it, so nothing would notice if a future capability edit broke it. This is
the cheapest finding in the report to close. Classification: **proposed technical solution** — one acceptance criterion
and one negative test in `WPA-11`'s adversarial suite (line 1916). Priority: **low**.

**JR-17 — the roadmap's account of the PO decision record is out of date, and its Task 0 is unachievable as a result.**
Roadmap §1 line 18 states that *"the historical wording for PO-04–06, PO-10–17, PO-21, PO-23 and PO-25 has not yet been
recovered"*. `AMSDP-PO-RESTORE-01-REPORT.md` recovered `PO-04`, `PO-05`, `PO-06` and `PO-10`–`PO-13` with their sources
(lines 20–26) and found the remaining seven **never allocated** (lines 27–35). The roadmap therefore names thirteen
unrecovered IDs where there are seven, of which zero are recoverable. Task 0's acceptance criterion — *"verbatim wording
and recorded outcome for each missing ID"* (line 122) — cannot be met without fabrication, which its own line 59 and
line 128 forbid. Classification: **existing PO decision not reflected** (the PO has declared the IDs never allocated)
and **editorial**. Priority: **critical** — Task 0 gates every subsequent task, so the whole roadmap is stopped on an
impossible step.

**JR-18 — MP-26's deferral and MP-47's separation are recorded in neither document.**
The 25 November 2026 decision deferred MP-04 **and MP-26**; the 26 November decision superseded it **for MP-04 only**.
MP-26 therefore remains deferred, and voice-pack **upload** (MP-47) is neither authorised by the MP-04 decision nor
mentioned in either document under review. `JR-02` covers the MP-04 error; the two survivors are recorded here so the
deferral picture is complete and neither is quietly absorbed into "voice-pack". Classification: **existing PO decision
not reflected**. Priority: **medium** — it is the difference between a deferred package and an authorised one.

---

## 7. Work-package dependency review

**7.1 The stated order, checked against the stated dependencies.** The sequence in §B.3 (lines 218–224) is
`WPA-1 → WPA-12 → WPA-2 → WPA-3 → WPA-4 → WPA-5 → WPA-6 → WPA-7 → WPA-8 → WPA-9 → WPA-10 → WPA-11`, with `WPA-13`
parallel after `WPA-7`. Checked against the `Depends on` column of §U.2 (lines 1905–1917), **every edge in the order is
a declared dependency and every declared dependency is respected** — the sequence is a valid topological order of the
graph the document itself defines. That is a genuinely well-built plan, and it is worth saying so before listing the
three places where the graph and the prose disagree.

**JR-19 — `M-6` is placed in four different places.** §N.2's package column gives `M-6` as *"after `WPA-5`"*
(line 1592); §N.3 gives the order `WPA-4 → WPA-5 → M-6 → WPA-7` (line 1613); §U.2 places `M-6` **inside** `WPA-5`'s
scope (line 1910, "…; `M-6`"); and §W.1 records `D-4` as delivered by *"`WPA-4`, `WPA-7`"* (line 1979). Three of the
four readings cannot all be right, and the difference matters: `M-6` is the *only* step that relaxes an existing
constraint, and §N.3 calls its position *"a security requirement, not a preference"* (line 1617). Classification:
**editorial**, with a security consequence if a reader implements `M-6` inside `WPA-5` before the read paths of `WPA-5`
are complete. Proposed correction: one statement — *`M-6` is executed at the end of `WPA-5`, after its read-path
resolution is merged, and before `WPA-7` begins* — carried into §N.2, §N.3, §U.2 and §W.1 alike. Priority: **high**.

**JR-20 — two competing package registers and two route inventories, with no stated precedence.**
Architecture §U.2 defines thirteen numbered packages and §B.3 says *"Proceed with the thirteen packages"* (line 216).
Roadmap Task 4 requires the PO to accept a *different* artefact — *"Ordered package plan"*, *"Requirements traceability
for each package"*, *"PO authorization recorded for the first package only"* (lines 210–216) — before any implementation
package starts, and Task 5 lists eight different foundation packages (lines 229–236) with *"Do not assume the order or
technical design of these packages is final until it is specified in the approved package plan"* (line 246).
Similarly, roadmap Task 3 defines `WPA-1` as *"Inventory existing API routes"* with its own acceptance evidence
(lines 184–194), while architecture §C.1 already presents a 168-route inventory and `WPA-1` is defined as the
handler-level table (line 1905). Neither document says which register governs, which inventory is authoritative, or
whether Task 4's "package plan" is §U.2 or a replacement for it. Classification: **editorial** — add one precedence
sentence. Priority: **medium** — the risk is duplicated work and a second, quietly divergent package list.

**JR-21 — `WPA-11`'s blocker list is stale.** §U.2 gives `WPA-11`'s blockers as *"test DB; deployment authority"*
(line 1916). `.clinerules` §15 has granted standing routine development deployment authority since 2026-12-06, so
"deployment authority" is no longer a blocker; the test database (`B-1`) remains a real one and needs its own approval
every time (§13.5). A stale blocker either delays a package unnecessarily or trains the reader to ignore the column.
Classification: **editorial**. Priority: **low**.

---

## 8. Security, governance and documentation compliance review

**8.1 Security review — what holds.** Read against `.clinerules` §3, the architecture is genuinely strong on the
things that usually fail: tenant key discipline (§G.1), fail-closed `404` semantics with the one correct `403`
exception (`G-I4`), server-side derivation of the principal's organisation from the token (never the body), no platform
capability on a tenant membership (`G-I6`), an append-only membership lifecycle (`G-M3`), a race-free constraint rather
than a UI check (`M-9`), explicit concurrency control rather than a read-then-write (`§J.2` step 0), and a stated
residual-identity limit rather than a claim of impossibility (§G.7). The three security items this review **did** find
are `JR-03` (replay promise with no store and no reachable branch), `JR-08` (a `409` denial is promised as audited but
the specified transaction cannot record it) and `JR-19` (`M-6`'s position, which §N.3 itself calls a security
requirement, is stated four ways). No finding contradicts a `.clinerules` non-negotiable; `JR-08` is the only one that
touches one directly.

**JR-22 — the roadmap's mandated report format is narrower than `.clinerules` §6, and reads as exhaustive.**
Roadmap §9 fixes twelve headings (lines 340–353) for every task report. `.clinerules` §6 requires every implementation
report to contain a **Governance and Skill Compliance** section — applicable documents, evidence they were followed,
real test results, deviations, and skills unavailable or not applicable — and §11 adds the placement statement. The
roadmap's list contains none of these and is headed *"Required report format after every task"*, so a compliant agent
would produce a non-compliant report. `.clinerules` §1 ranks governance above the roadmap, so the conflict resolves in
governance's favour — but the roadmap should say so. Classification: **editorial**. Priority: **medium**.

**JR-23 — two status vocabularies, both mandatory, neither mapped to the other.**
Roadmap §9 requires *"NOT STARTED / IN PROGRESS / BLOCKED / COMPLETED — AWAITING PO REVIEW / PO ACCEPTED"* (lines
356–361); `.clinerules` §7 requires *IMPLEMENTED / TESTED / VERIFIED / ACCEPTED* as the evidence standard. The two are
orthogonal — one describes a task's lifecycle, the other the strength of the evidence — but neither document says so, and
a report could plausibly be "COMPLETED — AWAITING PO REVIEW" while nothing is `TESTED`. Classification: **editorial** —
one sentence mapping the two. Priority: **low**.

**JR-24 — the roadmap was created in a folder the documentation index forbids as an output location, and is not
indexed.** `docs/governance/AMSDP_Docs_Index_V1.0.md` states that `docs/chatgpt/` *"is **not** among the §11 subject
folders"*, registers exactly **four** ChatGPT-produced documents in it, and closes with: *"until [the owner's decision on
merging the folder] is taken the folder stays exactly where it is, and **no agent may treat `docs/chatgpt/` as an
approved output location** (§11)"* (lines 1542–1564; open item **O-D/O-7**, line 345). The roadmap under review is a
**fifth** file in that folder, added on 10 December 2026, and it is not registered in the index — which §12 makes an
incomplete task in itself. This is a governance finding about the artefact's *home*, not its content, and it needs a PO
ruling rather than an agent's tidy-up: either the location is ratified for ChatGPT-produced planning documents, or the
document is migrated to `docs/plan/` (plans and roadmaps, ratified 2026-11-24) by a **recorded migration** — destination
collision check, byte-for-byte content preservation, SHA-256 before/after, and a manifest entry under `docs/governance/`.
This review did **not** perform either act. Classification: **new PO decision required** (`PD-7`, location) and
**documentation obligation** (index registration). Priority: **high** — it is the one finding in this report that is
already a governance breach rather than a risk of one.

**JR-25 — two unrelated decision sets share the identifiers `D-1` … `D-8`.**
Architecture V1.1's `D-1`…`D-8` are the RBAC/tenancy rulings of 2026-12-09 (§B.1 line 178; §W.1 lines 1976–1983).
A second, unrelated set of owner decisions labelled `D-1`…`D-8` was issued on 2026-12-04 for scheduling multi-period
behaviour, and is cited by that label in the Docs Index (line 6969) and in
`docs/implementation/AMSDP_Scheduling_P1_Multi_Period_Implementation_Report_V1.0.md` (line 5). Two governance documents
now use the same eight identifiers for different rulings, and the architecture additionally introduces sub-decisions
`D-5.1`…`D-8.2` inside the first set. Classification: **editorial**, with a naming ruling attached — prefix the RBAC set
(e.g. `RBAC-D-1`…`RBAC-D-8`) or the scheduling set, once, and record it. Priority: **medium** — this report had to
disambiguate every citation by hand, and a future reader will not have this report.

**8.2 Reviewed and found consistent — no finding raised.** Recorded so the absence is visible, not accidental:
the roadmap's prohibition on reading production databases (line 53) does not conflict with the architecture's `B-7`
read-only development-database query (a different database, and §13.4's procedure); the roadmap's Task 3 gate
(line 180) matches the architecture's `WPA-1` gate (line 1905); the roadmap's MVP exclusions (lines 322–334) do not
conflict with any package in §U; the roadmap's Bangladesh legal/payment validation requirements (lines 308–318) are
Release C/D concerns outside this foundation programme, and the architecture neither contradicts nor claims them; and
the architecture's protected-file register (§T) matches `.clinerules` §11's owner-controlled list.

---

## 9. Correction register

Single index of every finding in this report, with a unique identifier, its primary location, its classification and a
priority. **`Critical`** items stop work; **`High`** items must be fixed before the named package; **`Medium`** and
**`Low`** items are corrections of record. Nothing in this table has been changed by this review: every row is a
finding, not an edit.

| ID | Finding (short) | Primary location | Classification | Priority |
|---|---|---|---|---|
| JR-01 | `super_admin` rename listed as deferred but approved and assigned to `WPA-6` | Arch V1.1 §S 1835 vs §W.1 1982 / §U.2 1911 | Editorial — stale deferral | High (before `WPA-6`) |
| JR-02 | Voice-pack "untouched" vs PO reopening of MP-04 on 26 Nov, now implemented | Arch §S 1841; both documents silent | Editorial + PO decision not reflected | High |
| JR-03 | `D-8` `409` refusal makes the 10-minute idempotent replay unreachable; no replay store exists | Arch §J.2 1239, §J.4 1289, §U.2 1958 | Proposed technical solution + one PO decision | High |
| JR-04 | `M-3` assigned to `WPA-7`, claimed by the earlier `WPA-5` | Arch §N.2 1589, §U.2 1910, §B.3 220 | Proposed technical solution — split `M-3` | High (blocks `WPA-5`) |
| JR-05 | `Blocked by` column conflates implement-authorisation with acceptance eligibility | Arch §U.2 1910/1913 vs §W.3 `B-8` 2046 | Editorial (finding withdrawn, narrow point retained) | Low |
| JR-06 | Roadmap §3 repeals the standing PO authority in `.clinerules` §14/§15 by implication | Roadmap 55, 62–64 | PO decision not reflected | High |
| JR-07 | Flat ban on migrations contradicts §13.5 and the architecture's `M-1`…`M-9a` plan | Roadmap 54 | Editorial (stricter-rule clause 66 governs) | Medium |
| JR-08 | `409` denial promised as audited; the specified transaction cannot record it | Arch §J.4 1285/1259, `G-M5` 883, 1247–1248 | Proposed technical solution | High |
| JR-09 | One-managed-org index given with two different role predicates, neither contextualised | Arch §G.6 858–864 vs §N.2 1595–1596 | Editorial + `D-8.1` open | Medium |
| JR-10 | No floor level in the model; business rules define no floor either | Arch §C, §G.1, §G.4, §N.2; BR 171–183, 351–352 | **New PO decision** (`PD-1`) | **Critical** |
| JR-11 | Floor Assistant and Doctor Assistant collapse into one `assistant` role | Arch §E 715, §G.4 827 | **New PO decision** (`PD-2`) + architecture extension | High |
| JR-12 | No effective-dated role change, no scheduled state, no retained version history | Arch §G.8 926, §U.2 1909 | **New PO decision** (`PD-3`) | High |
| JR-13 | Receptionist branch scope optional in schema, mandatory in the PO model | Arch §G.1 779, §G.4 820 | **New PO decision** (`PD-8`) + editorial | Medium |
| JR-14 | Org types are a column and a payload field, with no per-type level rules | Arch 310, 1241 | **New PO decision** (`PD-1`, joint) | Medium |
| JR-15 | "Patient" in the PO role list vs IAM §3.1 "not a principal" (`OWNER-APPROVED`) | Roadmap 91–96; Arch §S 1839 | **New PO decision** (`PD-4`) | High |
| JR-16 | "Operational ≠ clinical access" holds by construction but is untested | Arch §G.3 815; §V acceptance criteria | Proposed technical solution (one test) | Low |
| JR-17 | Roadmap's decision-recovery state is stale; Task 0 is unsatisfiable as written | Roadmap 18, 115, 122 | PO decision not reflected + editorial | **Critical** |
| JR-18 | MP-26 stays deferred and MP-47 is unauthorised, in neither document | PO decisions 25/26 Nov | PO decision not reflected | Medium |
| JR-19 | `M-6` placed four different ways; §N.3 calls its position a security requirement | Arch §N.2 1592, §N.3 1613, §U.2 1910, §W.1 1979 | Editorial (security consequence) | High |
| JR-20 | Two competing package registers and two route inventories, no precedence rule | Roadmap 184–194, 210–236 vs Arch §U.2 | Editorial | Medium |
| JR-21 | `WPA-11` blocker "deployment authority" is stale since `.clinerules` §15 | Arch §U.2 1916 | Editorial | Low |
| JR-22 | Roadmap's mandated report format omits the `.clinerules` §6 compliance section | Roadmap 340–353 | Editorial | Medium |
| JR-23 | Two status vocabularies (roadmap §9 vs `.clinerules` §7), unmapped | Roadmap 356–361 | Editorial | Low |
| JR-24 | Roadmap sits in `docs/chatgpt/` — not an approved output location — and is unindexed | Docs Index 1542–1564, 345 | **New PO decision** (`PD-7`) + documentation obligation | High |
| JR-25 | Two unrelated decision sets share `D-1`…`D-8` | Arch §B.1 178, §W.1 1976–1983; Docs Index 6969 | Editorial + naming ruling | Medium |

**9.1 Counts by classification.** New PO decision required: **7** (`JR-10`, `JR-11`, `JR-12`, `JR-13`, `JR-14`, `JR-15`,
`JR-24`). Existing PO decision not reflected: **4** (`JR-02`, `JR-06`, `JR-17`, `JR-18`). Proposed technical solution:
**4** (`JR-03`, `JR-04`, `JR-08`, and `JR-16`'s one-line test). Editorial: **10**. By priority: **2 critical**
(`JR-10`, `JR-17`), **11 high**, **8 medium**, **4 low** (a finding may carry two classifications and is counted at its
highest priority). **No finding requires an implementation change to be made now**, and no finding has been resolved by
this review.

---

## 10. Unresolved PO decisions

Nothing in this section is a design error, and nothing here is resolved by this review. It lists (10.1) the decisions
each document already says are the PO's, (10.2) the decisions this review found to be *missing* — cases where a question
must be answered before design can proceed and neither document asks it, (10.3) the identifier set the PO has declared
closed, and (10.4) what was deliberately left untouched.

**10.1 The architecture's own eight open sub-decisions (§W.1, lines 1990–1997).** Listed for completeness; each already
carries a recommendation and a named blocking package, and `B-8` (line 2046) fixes their timing — a ruling on each before
the dependent package is **accepted**, not before it is implemented:

| ID | Question | Recommendation as written | Blocks |
|---|---|---|---|
| `D-8.1` | Does `branch_admin` count as a *managed* organisation role for `M-9`? | No — `org_admin` and `amsdp_admin` only | `WPA-8` final predicate |
| `D-8.2` | Which identity artefact upgrades proofing beyond e-mail/mobile? | BMDC number for doctors; nothing general in the MVP | `WPA-7` scope |
| `D-5.1` | Is `staff_users.username` per-organisation or globally unique? | Stay global in this programme | `WPA-7` migration |
| `D-5.2` | Is mobile required, or optional until a provider exists? | Optional; e-mail is the MVP channel | `WPA-7`, `WPA-13` |
| `D-6.1` | Re-login on expiry, or a rotating refresh token? | Re-login in the MVP | `WPA-5` |
| `D-7.1` | The exact constant and label for `amsdp_admin` | As written in §K.5 | `WPA-6` |
| `D-7.2` | When `R-3` (alias removal) is scheduled | After one full token lifetime, evidenced | `WPA-6` |
| `I-2` | Separate platform username namespace from the tenant one? | Yes — separate table, separate uniqueness | `WPA-6` |

**10.2 Decisions this review finds missing (`PD-1` … `PD-8`).** Each is a question the documents raise but do not put to
the PO, or a PO statement the documents do not convert into a decision. Each is asked **once**, with the consequence of
leaving it unanswered. None is answered here.

**`PD-1` — the hierarchy: is there a floor level, and do the four organisation types carry different level rules?**
*(`JR-10`, `JR-14`.)* The roadmap requires organisation → branch → floor → room/chamber with levels optional; the
business rules require organisation → branch → departments (optional) / consultation rooms (optional) and forbid forcing a
single-location chamber into a multi-level structure; the architecture has organisation → branch only. Three documents,
three models. If unanswered: the Floor Assistant role cannot be scoped, room-level resources cannot be assigned, and the
provisioning payload's `facility_type` governs nothing. Options are the PO's: adopt floors, adopt departments-or-rooms
without floors, or make the level model a per-organisation-type configuration.

**`PD-2` — are Floor Assistant and Doctor Assistant one role or two, and what does each see?**
*(`JR-11`.)* The roadmap assigns them different scopes (a floor's doctors' queues; one doctor); the architecture has one
`assistant` role. If unanswered: `WPA-4` will build one role, and the queue scoping the PO has described cannot be
expressed afterwards without a migration. A third option — one role whose scope is *data* (floor *or* doctor) rather
than a role name — is technically available and is the cheaper design; it is the PO's call which model is intended.

**`PD-3` — is effective-dated role change in MVP scope?** *(`JR-12`.)* The roadmap requires scheduling a change for a
future effective time, with the old assignment ending and the new beginning automatically, and history retained. The
architecture has current-state membership plus audit. If unanswered: the roadmap's rule stays unimplemented and
unowned, and no package is even sized for it. The three shapes are: scheduled transitions with a job; immediate
transitions with a recorded `effective_from` and full version history; or immediate transitions with audit only
(the architecture's present state, which cannot answer "who held this role on a date").

**`PD-4` — may a patient hold an account?** *(`JR-15`.)* The roadmap lists Patient among the supported roles; IAM §3.1
(`OWNER-APPROVED`) says a patient is *"explicitly not a principal"*, and the architecture defers the patient portal on
that basis. If unanswered: an agent may read the roadmap's role list as authorisation to build a patient principal
against an approved specification. The answer is one sentence, and it changes nothing about the schema either way
because the deferral holds until it is given.

---

**`PD-5` — which verification provider, and is verification a launch gate?** *(`T16`, `B-2`, §I.5.)* The architecture
specifies a provider-neutral adapter and no provider; `D-5.2` keeps mobile optional "until a provider exists"; the
roadmap defers all live-provider validation. If unanswered: `WPA-13` ships an adapter that nothing calls, and the
onboarding flow's `verified` contact requirement (`G-M2`) rests on an artefact the MVP cannot produce. The decision is
about *scope*, not about choosing a vendor: is a verified contact detail required for MVP acceptance, or is an
unverified-but-confirmed address sufficient?

**`PD-6` — may one person hold operational roles in two organisations at the same time?** *(`§3.4`, `G-I1`.)* `G-I1`
permits one active membership per (person, organisation) and is silent on simultaneity across organisations; `D-8`'s
one-managed-organisation rule covers administrators only. The roadmap says *"one active operational role at a time"*
without saying whether that is per organisation or globally. If unanswered: a multi-organisation receptionist is either
impossible or silently possible depending on which sentence a reader trusts. Note the interaction with `JR-03`: the
answer constrains what the onboarding sequence must refuse.

**`PD-7` — is `docs/chatgpt/` a ratified home for planning documents?** *(`JR-24`.)* The documentation index says no
agent may treat that folder as an approved output location and that its future is the PO's decision; the roadmap was
created there and is not indexed. If unanswered: the roadmap's governance status is ambiguous and the index stays
incomplete. The acts available are (a) ratify the location, or (b) migrate to `docs/plan/` by a recorded migration with
a manifest entry. Both are the PO's to choose; this review performed neither.

**`PD-8` — must a receptionist membership carry a branch?** *(`JR-13`.)* `branch_id` is nullable; the roadmap says
receptionists are assigned to a specific branch. If unanswered: nothing in the schema, and nothing planned, prevents a
branch-less receptionist, which is the exact shape of a cross-branch data leak in a queue view. The choice is a NOT NULL
constraint on a role-conditioned basis (a check constraint or a trigger, since the column must stay nullable for
organisation-level roles) or an explicit statement that branch-less operational roles are permitted.

**10.3 Identifiers the PO has declared closed.** `PO-14`, `PO-15`, `PO-16`, `PO-17`, `PO-21`, `PO-23` and `PO-25` were
**never allocated** (`AMSDP-PO-RESTORE-01-REPORT.md`, lines 27–35) and `PO-04`, `PO-05`, `PO-06`, `PO-10`–`PO-13` are
recovered with their sources (lines 20–26). No further recovery task exists, and none should be attempted. The roadmap's
Task 0 still demands wording for thirteen IDs and is unsatisfiable (`JR-17`); the correction is to the roadmap, not to
the record.

**10.4 What this review did not decide.** It took no policy position on any `PD-n` or `D-x.y` question; it did not
propose a provider, a floor model, a role count, an effective-dating mechanism or a folder; it did not modify either
document, the documentation index, any register or any code; and it did not choose between the roadmap's package register
and the architecture's. Where a preferred option is visible in the text, it is the respective document's preference and
is attributed to it — never to this review.

---

## 11. Proposed revision sequence

An order of record corrections, offered to the Product Owner to accept, reject or reorder. It is **not** an approval, not
a work order, and it authorises no implementation step; it exists so that the corrections above cannot be applied in an
order that creates a new contradiction. Each step names only documents — no step names code.

**Step R1 — no-decision corrections (both documents, editorial only).** `JR-01`, `JR-05`, `JR-07`, `JR-09`, `JR-19`,
`JR-20`, `JR-21`, `JR-22`, `JR-23`, `JR-25`. These need no PO ruling and no new information: each is a stale statement,
a missing precedence sentence, or a citation that has moved. `JR-19` (`M-6`'s position) is placed first inside this step
because the same wording must be corrected in four places at once, or a reader will follow a different one. `JR-09` must
follow `JR-19` so that the `M-9` predicate is stated against the corrected package order.

**Step R2 — decisions the PO already took, restated in the documents.** `JR-02`, `JR-06`, `JR-17`, `JR-18`. This step
requires no new decision; it requires that four recorded PO positions (the 26 November MP-04 supersession, the standing
`.clinerules` §14/§15 authority, the PO-RESTORE-01 recovery, the MP-26 deferral and MP-47 separation) appear in the
documents that currently contradict or omit them. `JR-17` must land before any roadmap task is attempted, because Task 0
is unsatisfiable until it does.

**Step R3 — PO rulings on the eight architecture sub-decisions (`D-8.1`, `D-8.2`, `D-5.1`, `D-5.2`, `D-6.1`, `D-7.1`,
`D-7.2`, `I-2`).** No document edit precedes these; §W.1 already states each question, so the work is a ruling, not an
edit. Per `B-8` they gate **acceptance**, not implementation, so they may run in parallel with R4 without blocking it.

**Step R4 — PO rulings on `PD-1` … `PD-8`, then the architecture extension they imply.** `PD-1`, `PD-2`, `PD-3` and
`PD-8` are grouped because one decision-shape answers all four (what a role is scoped to); `PD-4`, `PD-5`, `PD-6` and
`PD-7` are independent and can be answered in any order. Only after these rulings can Architecture V1.2 express the
operational role model the PO has described (`JR-10` … `JR-14`), and only after V1.2 can `WPA-4`'s scope be written with
any confidence that it will not need a second migration.

**Step R5 — the smallest technical corrections, which need no ruling at all.** `JR-04` (split `M-3`), `JR-08` (audit the
`409` outside the rolled-back transaction), `JR-16` (one acceptance criterion plus one negative test) and the
replay-store half of `JR-03`. These are design corrections inside a document the PO has already approved in principle,
so they belong in the next architecture revision rather than in a separate decision cycle. The *policy* half of `JR-03`
— refuse or replay — is a `PD-n`-class question and goes to R3/R4, not here.

**Step R6 — the two acts this review deliberately did not perform.** `JR-24`: a PO ruling on the roadmap's location
(`PD-7`), followed by either ratification or a recorded migration with a manifest entry and an index update. Until this
step is taken, the roadmap remains outside the indexed document set and its authority is undefined — which is why it is
placed last even though it is the report's only already-standing governance breach: a migration performed before the
content corrections would simply move an uncorrected document, and would need repeating.

**11.1 What is not in the sequence.** No step re-opens `.clinerules`, the Business Rules, the MVP scope, the IAM
specification or any owner-controlled document; no step withdraws a PO decision; no step proposes a V1.2 outline. The
sequence orders corrections to two documents and rulings the PO must give — nothing else.

---

## 12. Limitations of this review

**12.1 What was read, and how.** `D1` — `docs/architecture/AMSDP_RBAC_Multi_Tenancy_and_Self_Service_Onboarding_Architecture_V1.1.md`,
**2,218 lines** — and `D2` — `docs/chatgpt/AMSDP-Cline-Implementation-Roadmap-PREPARATION-ONLY.md`, **378 lines** — were read
in full in this session at `HEAD = 4e1efe1`. Supporting documents were read in the sections cited: the PO decision records of
25 November, 26 November and 2 December 2026, `AMSDP-PO-RESTORE-01-REPORT.md`, `AMSDP_Business_Rules_V1.0.md` (hierarchy and
single-location sections), the IAM specification (§3.1), `docs/governance/AMSDP_Docs_Index_V1.0.md` (selected sections),
the audit and plan registers, and the MP-23/MP-04 implementation report header. `.clinerules` was applied as the governing
instruction file throughout.

**12.2 Static re-verification performed.** At `HEAD = 4e1efe1`: **168** route decorators counted in `backend/`, **23** Alembic
revisions in the migration chain, and `staff_users.organization_id` confirmed **NOT NULL**. These are the only runtime-tree
facts this report asserts, and they were re-derived rather than taken from either document.

**12.3 What was *not* verified.** No database was read, no service was called, no browser check was run, no test suite was
executed, and no migration was applied — by design (`§1.4`). Business-rule, IAM and register citations are as the documents
state them, not independently proven. The report makes no `VERIFIED` claim of any kind, in the sense of `.clinerules` §7,
about any implementation.

**12.4 Reading-instrument gaps, disclosed.** Several line-range reads issued through PowerShell (`Get-Content` with a range),
`findstr` and one `read_files` call against the roadmap returned **empty output** in this session, and were re-issued
individually before use. Line anchors in this report therefore rest on the earlier **full** reads of `D1` and `D2` in this
session, spot-checked where a claim was load-bearing; they were not re-verified line-by-line afterwards. If any anchor is
challenged, the quoted sentence — not the line number — should be treated as the citation, and the anchor re-derived. This
is a limitation of the instrument, not a claim of precision.

**12.5 Scope discipline.** The mandate was one read-only report across thirteen sections. This review made **no** policy
decision, proposed **no** preferred answer to any `PD-n` or `D-x.y`, modified **neither** document under review, did not
touch `.clinerules`, the Business Rules, the MVP scope, the IAM specification, the documentation index, any register, any
manifest or any code, and performed no migration, no re-indexing, no commit and no deployment. Where a document states a
preference, it is attributed to that document. Findings that would have required a judgement call were recorded as
questions, not conclusions — `JR-05` was withdrawn rather than argued, and the eight `PD-n` items are questions with
consequences, not recommendations.

**12.6 Single-reviewer limitation.** One pass, by one reviewer, on 10 December 2026. No second reader has checked the
traceability matrix or the contradiction register. The matrix (`§4`) is a claim about where requirements *land*, and a
second reader would be expected to find at least a few rows arguable. The register (`§9`) is the part most worth
re-checking, because a mis-cited line in a table is invisible to the reader who trusts the table.

**12.7 What this report is not.** It is not an approval of either document, not a rejection of either, not a project plan,
not a V1.2 outline, and not authorisation to begin any package. Architecture V1.1 remains `APPROVED` as the Product Owner
approved it; the roadmap remains `PREPARATION ONLY` as its own header states. This report adds findings and questions to
the record and nothing else.

## 13. Review close and stop statement

**Review complete.** All thirteen mandated sections are present: authority order and sources (§2), PO decision
reconciliation (§3), requirement traceability (§4), internal contradictions (§5), missing and weakened requirements (§6),
work-package dependency review (§7), security and governance review (§8), the correction register (§9), unresolved PO
decisions (§10), the proposed revision sequence (§11) and the limitations (§12), under the verdict in §1.

**Twenty-five findings, eight new decisions requested, no decisions taken.** `JR-01` … `JR-25` are registered once each in
§9 with a classification and a priority. `PD-1` … `PD-8` in §10 are questions addressed to the Product Owner; none is
answered here, and none is a disguised recommendation. Two findings are **critical** and both are corrections of
record, not code: the operational role model the PO has described has no home in the architecture (`JR-10`, with
`PD-1` … `PD-3`, `PD-8`), and the roadmap's Task 0 cannot be completed because it asks for wording the PO has already
declared never allocated (`JR-17`).

**What this review did.** It read both documents in full and their governing sources, re-verified three static facts about
the repository, compared every PO-stated rule against the design, the migrations, the packages and the acceptance
criteria, and wrote this one file. It created
`e:\amsdp\docs\po-recovery\AMSDP-ARCHITECTURE-ROADMAP-JOINT-REVIEW-REPORT.md` and nothing else. No other file in the
repository was created, modified, moved, renamed, deleted, re-indexed or staged. For the record, the working tree at
`HEAD = 4e1efe1` already carried unrelated modifications under `frontend/` and unrelated untracked documents and
directories when this review started; none of them is attributable to this review, and none was touched, staged or
reverted.

**What this review did not do, and will not do without a further instruction from the Product Owner.** It did not
correct either document; it did not answer a single `PD-n` or `D-x.y` question; it did not approve or reject the roadmap
or the architecture; it did not migrate, index or ratify the roadmap's location; it did not run a migration, a seed, a
test suite or a deployment; and it did not begin `WPA-1`.

**Stop.** The next act is the Product Owner's: accept, reject or re-scope the findings in §9 and answer whichever of the
`PD-1` … `PD-8` questions in §10 they choose to answer now. Work does not begin on any package, correction or migration
until that response is recorded.

<!-- END OF REPORT -->
