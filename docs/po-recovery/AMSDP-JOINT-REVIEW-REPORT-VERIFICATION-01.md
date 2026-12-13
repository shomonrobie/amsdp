# AMSDP — Verification of the Architecture × Roadmap Joint Review Report (Verification 01)

**Task ID:** AMSDP-JR-VERIFY-01 · **Type:** read-only verification · **Authorisation:** Product Owner, verification only
**Subject under verification:** `docs/po-recovery/AMSDP-ARCHITECTURE-ROADMAP-JOINT-REVIEW-REPORT.md` (817 lines)
**Repository:** `E:\amsdp` · **Branch:** `hackathon-mvp` · **Revision verified:** `HEAD = 4e1efe16bdb1df350d9a4b34d9f8ab0ac487727a`
(the commit whose message records publication of `700b506`; the joint review states `4e1efe1` at line 54 — **confirmed**)
**Written by:** Cline (Windows workstation) · **Files created:** this one · **Files modified:** none
**Implementation authorisation:** NONE · **Corrections applied:** NONE · **WPA-1 begun:** NO

---

## 1. Executive verdict

**The joint review is substantially sound. Three of the five concerns carried into this verification are CONFIRMED
CORRECT; two are CONFIRMED ERRORS, and the JR-03 decision-register gap is the most material defect in the report.**

| Concern carried into this verification | Verdict |
|---|---|
| Architecture V1.1 approval status | **PARTIALLY CORRECT.** Right in the title block (line 13), §1.4 (line 96), §2.3 (line 148) and PD-7; **materially wrong in §12.7 (line 781)** and wrong in §11 R5 (line 725). §4, **V-01/V-02** |
| MP-04 implementation versus PO acceptance | **CONFIRMED CORRECT.** Scope approval, implementation, testing, verification and acceptance are kept apart exactly as the 25/26 November records and the MP-04 report do. One wording defect (§1.2 line 49). §5, **V-10** |
| JR-03 requiring a PO decision absent from the PD register | **CONFIRMED ERROR.** JR-03 says "with one **new PO decision**" (line 292) and §11 routes it "to R3/R4" (line 727), but §10 contains no such `PD-n`. §7, **V-03** |
| Classification counts and decision totals | **ARITHMETICALLY CORRECT** — every count reconciles exactly to 25 findings (2/11/8/4 by priority; 7/4/4/10 by dominant class) — **but the counting rule is never stated** and the 7-versus-8 reconciliation is never explained. §9, **V-15** |
| Executive summary vs register vs unresolved decisions vs stop statement | **PARTIALLY CORRECT.** The four sections agree on every material claim except the approval status (V-01/V-02) and the JR-03 decision (V-03). §9.4 |

Additional findings of this verification (**not** carried in from the previous review):

1. **§12.7 asserts a PO approval that does not exist.** Line 781: *"Architecture V1.1 remains `APPROVED` as the
   Product Owner approved it"*. Architecture V1.1's own status line reads `REVISED · AWAITING PO APPROVAL OF THE
   ARCHITECTURE` (D1 line 24); the roadmap states the opposite twice (lines 20, 372); the review's own §1.4 says it
   "remains **unapproved**" (line 96); and no record in `docs/` states that the architecture was approved. **This is
   the exact question the verification was asked to test, and it fails.**
2. **JR-24 misstates the folder arithmetic, and understates its own finding.** `docs/chatgpt/` holds **seven** `.md`
   files. The index's section heading says *"four ChatGPT-produced planning documents"* (line 1540) and line 1542 says
   *"`find docs -type f -name '*.md'` reports **four** documents"* — a command that in fact reports seven. Four are
   tabled (1555–1558), two more are referenced elsewhere in the index (`Master_Implementation_Programme_Task_List`
   ×4, `Project_Handover_2026-11-20` ×1), and **one has zero index mentions: the roadmap**. So JR-24's substance is
   confirmed and is in fact stronger than it claims; its *"fifth file"* arithmetic is wrong. The index also instructs
   at line 1563 that *"no agent may treat `docs/chatgpt/` as an approved output location"* — which confirms JR-24's
   governance point outright.
3. **The "168 route decorators still hold" claim is wrong, and the reason matters.** The architecture's own per-module
   table (§C.1, lines 274–285) sums to exactly **168** (90 write / 78 read, line 268), and this verification reproduced
   **35 of its 36 per-file counts exactly** — but `organization/doctor_name_announcement.py` now carries **7** routes,
   not the **3** the architecture records. The tree therefore holds **172** (92 write / 80 read) at `4e1efe1`: the
   architecture's count is stale by four routes, and those four sit in the announcement-configuration surface that MP-04
   re-opened on 26 November — the very staleness `JR-01`/`JR-02` allege. The review's *"the architecture's counts are
   not stale"* (lines 87–88) is **CONFIRMED ERROR** (**V-05**), and it is the one place where its optimism weakens its
   own findings. The other two static facts hold: **23** Alembic version files, and `staff_users.organization_id`
   `NOT NULL` (`models.py` 201).

4. **Thirty-five line anchors were re-derived from primary files.** All but four are exact — a better result than
   the review's own §12.4 limitation predicts. Evidence in §11.

**Nothing here corrects the joint review, answers any `PD-n` or `D-x.y` question, or authorises any act.** The joint
review's stop statement (§13, lines 813–815) is accurate and remains in force.


---

## 2. Sources actually inspected

Every source below was opened in this session. Nothing is described from memory or from the joint review's summary.

| # | Source | What was read | Availability |
|---|---|---|---|
| S1 | `.clinerules` | §1 precedence, §3 non-negotiables, §6, §7 evidence standard, §9, **§11**, **§12**, **§13**, **§14**, **§15** | available; loaded as agent instruction |
| S2 | `docs/po-recovery/AMSDP-ARCHITECTURE-ROADMAP-JOINT-REVIEW-REPORT.md` | full (lines 1–817) plus per-line grep for identifier integrity | available |
| S3 | `docs/architecture/AMSDP_RBAC_Multi_Tenancy_and_Self_Service_Onboarding_Architecture_V1.1.md` | status block, §A.2, §A.3, §B.1, §B.3, §B.4, §C, §E, §G.1–§G.8, §J.1–§J.4, §K.5, §N.2, §N.3, §Q.1, §S, §T, §U.2, §V, §W.1, §W.3; 2,218 lines | available |
| S4 | `docs/chatgpt/AMSDP-Cline-Implementation-Roadmap-PREPARATION-ONLY.md` | full (lines 1–378) | available |
| S5 | `docs/decisions/AMSDP_Owner_Decisions_25_November_2026_V1.0.md` | §2.4 (PO-05), MP-04/MP-26 rows | available |
| S6 | `docs/decisions/AMSDP_Owner_Decisions_26_November_2026_V1.0.md` | authority block, MP-04 Option B, PO-05 supersession, MP-26 deferral, §3.2 | available |
| S7 | `docs/decisions/` (folder, incl. `..._2_December_2026_V1.0.md`) | grep for `D-[1-8]`, PO-05, MP-04, MP-26, MP-47 | available — **no `D-1`…`D-8` record found** |
| S8 | `docs/po-recovery/AMSDP-PO-RESTORE-01-REPORT.md` | lines 1–105, including the never-allocated declaration | available |
| S9 | `docs/implementation/AMSDP_MP-23_MP-04_Implementation_Report_V1.1.md` | header and §0–§1 (status table, defect table) | available |
| S10 | `docs/governance/AMSDP_Docs_Index_V1.0.md` | `chatgpt/` section (1540–1564), line 345, Revision 131 (6969), Revision 169 (9042–9049) | available |
| S11 | `docs/product/AMSDP_Business_Rules_V1.0.md` | 168–185 (hierarchy), 255–268 (§7.5 Assistant), 344–356 (single location) | available |
| S12 | `docs/architecture/saas/AMSDP_Identity_and_Access_Management_Specification_V1.0.md` | §3.1 (heading 109; lines 115, 117) | available |
| S13 | `backend/common/models.py` | 198–205 (`staff_users.organization_id`) | available |
| S14 | `backend/` tree | route-decorator count; `alembic/versions` file count (read-only) | available |
| S15 | Git | `git rev-parse HEAD`, `git status --porcelain`, `git show -s 700b506`, `git ls-files docs/chatgpt` | available |

**Unavailable / not found:** no file in `docs/decisions/` records the RBAC decisions `D-1`…`D-8`; no record anywhere
in `docs/` states that Architecture V1.1 itself was approved. Both absences are load-bearing and are treated as
evidence (§3), never as gaps to be filled by inference.

---

## 3. Verification methodology and repository revision

**Method.** Read-only. Nine checks, run independently of the previous review's conclusions:

1. **Identifier integrity by machine, not by eye.** Line-scan of the joint report for every `JR-nn`, `PD-n`, `R1`–`R6`
   token: existence, count per section, absence of out-of-range identifiers.
2. **Anchor re-derivation.** Each load-bearing citation re-opened at the cited line and the quoted words compared.
3. **Approval-state archaeology.** Repository-wide grep for the exact status strings (`AWAITING PO APPROVAL OF THE
   ARCHITECTURE`; `Architecture V1.1` + approve/accept) to establish what the *records* say rather than what either
   document says about the records.
4. **Decision-record interrogation.** The decision files were searched for `D-[1-8]`, PO-05 and the three work-package
   identifiers; the MP-04 report was read for its own status table.
5. **Arithmetic recomputation** from the §9 rows, by three independent groupings (dominant class, component, priority).
6. **Static-fact recount** (routes, Alembic versions, nullability).
7. **Folder and index inventory** (`Get-ChildItem`, `git ls-files`, `Select-String` counts).
8. **Commit verification** (`git show -s 700b506`).
9. **Adversarial reading** of §1.1–§1.5, §11, §12 and §13 for claims stronger than their evidence.

**Revision.** `HEAD = 4e1efe16bdb1df350d9a4b34d9f8ab0ac487727a`, branch `hackathon-mvp`, matching the joint review's
stated `4e1efe1` (line 54). The working tree carried **16** entries before this task (modified `frontend/` files and
untracked documents/directories) — **all preserved, none touched, nothing staged, committed or reverted.**
`700b506908efa53fcb095109523db580f017a8a6` exists, dated **Thu Dec 10 08:59:37 2026 +0600**, subject *"WPA-0
Revision 2: record D-1..D-8 as approved, reconcile ADR-SAAS-014 without rewrite, register B-1..B-8"* — matching the
joint review's quotation at §3.3 (line 216).

**Classification discipline.** A **report-writing error** (V-number) is a defect in the joint review: wrong count,
missing register row, mis-cited line, self-contradictory sentence. A **product-policy question** is a matter only the
Product Owner can settle. The two are never merged: V-numbers are the former; §13 lists the latter.

---

## 4. Approval-status verification

### 4.1 What the authoritative records actually say

| Evidence | Source, line | Text | Weight |
|---|---|---|---|
| Architecture V1.1 status line | S3 line 24 | `REVISED · AWAITING PO APPROVAL OF THE ARCHITECTURE` | **decisive, positive** |
| Architecture V1.1 §B.3 | S3 lines 1905, 1919–1920 | `WPA-1` blocked by *"**PO approval of the architecture**"*; *"nothing at all begins before the Product Owner approves this revised architecture"* | decisive |
| Architecture V1.1 §B.2 | S3 lines 226–230 | *"What remains is: **the Product Owner's approval of this revised architecture**"* | decisive |
| Roadmap | S4 line 20 | *"Architecture V1.1 remains a separate approval gate and must not be treated as approved by the consolidated PO direction."* | decisive, negative |
| Roadmap | S4 lines 21, 180 | `WPA-1` *"must not begin until Architecture V1.1 has been explicitly approved"* / `Status: NOT AUTHORIZED — requires explicit Architecture V1.1 approval` | decisive |
| Roadmap | S4 line 372 | *"do not treat Architecture V1.1 as approved"* | decisive |
| Docs Index Rev. 169 | S10 lines 9044–9046 | *"The Product Owner approved the eight decisions `D-1`…`D-8`; this revision records them as **rulings**"* — **about the decisions, not the architecture** | decisive distinction |
| `docs/decisions/` | S5–S7 | **no file records `D-1`…`D-8`**; grep for `D-[1-8]` returns only `MD-19` substrings | confirms the review's §3.3 |
| Publication commit | S15 `700b506` | subject *"record D-1..D-8 as approved"* — again the decisions, not the architecture | confirms §3.3 |
| Any PO approval of V1.1 | — | **not found anywhere in `docs/`** | **absence is evidence** |

### 4.2 The eight states, kept apart

| State | Standing | Evidence |
|---|---|---|
| Document **authored** | V1.1 authored and published | S3, 2,218 lines; Docs Index Rev. 169 |
| Document **reviewed** | reviewed by the joint review and now by this verification | S2 §1–§13 |
| **PO decision approved** | `D-1`…`D-8` recorded `APPROVED` | S3 lines 24, 178, 1974–1983; S10 9044 |
| **Architecture approved** | **NO** | S3 line 24; S4 lines 20–21, 180, 372 |
| Implementation **completed** | `WPA-0` only | S3 line 1904 |
| Implementation **tested** | not at architecture level | S3 line 1904 (all other rows `—`) |
| Implementation **verified** | no | S3 §A.3 lines 99–108 |
| Deliverable **ACCEPTED** | no — *nothing* is accepted | S3 §A.3; S2 §12.3 |

### 4.3 Verdict on each statement in the joint review

| Joint-review line | Statement | Verdict |
|---|---|---|
| 13 | *"Architecture V1.1 remains **AWAITING PO APPROVAL**; `D-1`…`D-8` recorded as `APPROVED`"* | **CONFIRMED CORRECT** — matches S3 line 24 exactly and gets the decisions/architecture distinction right |
| 30 | *"refuses to claim `TESTED`/`VERIFIED` anywhere (§A.3, lines 99–108)"* | **CONFIRMED CORRECT** — S3 99–108 say no statement is `TESTED`, `VERIFIED` or `ACCEPTED` |
| 95–97 | *"Passing this review does not approve anything… remains **unapproved**… baseline remains **not finally ratified** (roadmap line 19)… `WPA-1` gate (roadmap lines 21, 180) untouched"* | **CONFIRMED CORRECT** — S4 lines 19, 21, 180; S3 line 1905 |
| 148 (§2.3) | *"`WPA-0` complete; `WPA-1` not authorised; the roadmap is preparation-only"* | **CONFIRMED CORRECT** — S3 1904/1905; S4 line 3 (`PREPARATION ONLY — NOT AUTHORIZED FOR EXECUTION`) |
| 725 (§11 R5) | *"These are design corrections inside a document the PO has already approved in principle"* | **CONFIRMED ERROR (contradiction).** No PO approval of V1.1 exists; S3 line 24 says it *awaits* approval. **V-02** |
| 781–782 (§12.7) | *"Architecture V1.1 remains `APPROVED` as the Product Owner approved it; the roadmap remains `PREPARATION ONLY`"* | **CONFIRMED ERROR (material contradiction).** The second clause is right; the first is contradicted by S3 line 24, S4 lines 20/372 and the review's own line 96. **V-01** |
| 782 | *"the roadmap remains `PREPARATION ONLY` as its own header states"* | **CONFIRMED CORRECT** — S4 line 3 |
| 793–794 (§13) | *"`PD-1`…`PD-8`… none is answered here, and none is a disguised recommendation"* | **PARTIALLY CORRECT** — nothing is *answered* (the material half holds); `PD-2` leans. §7.4 |

**Conclusion on the approval question.** The review's dominant treatment is correct and unusually careful; §12.7 and
§11 R5 are two sentences that undo it. Because §12.7 sits where a reader goes to learn what the report does and does
not establish, the defect is material rather than cosmetic: it is the **only sentence in the repository** that asserts
a Product Owner approval of Architecture V1.1, and it is false as at `4e1efe1`.

---

## 5. MP-04 / MP-23 status verification

| Question | Primary evidence | Joint review says | Verdict |
|---|---|---|---|
| Was MP-04 **scope-approved**? | S5 line 75 (§2.4): `PO-05: Approve Option C — defer MP-04 and MP-26`; S6 line 19: `MP-04 \| Option B — re-open and implement the complete approved administration UI scope`; S6 line 20: `PO-05 \| SUPERSEDED for MP-04` | re-opened 26 Nov; supersession **for MP-04 only** (§2.3, §3.1, JR-02) | **CONFIRMED CORRECT** |
| Is **MP-26** still deferred? | S6 line 49: *"**Still deferred:** MP-26 (W5 installer) remains behind PO-05"*; S5 line 359: MP-26 `DEFERRED` | JR-18: stays deferred | **CONFIRMED CORRECT** |
| Is **MP-47** separate and unauthorised by MP-04? | S9 lines 13–18: voice-pack upload is *"a **separate work package (MP-47)** and is *not* part of MP-04"*, authority 26 Nov §7 | JR-18: separate | **CONFIRMED CORRECT** |
| Was MP-04 **implemented**? | S9 line 48: `MP-04 … IMPLEMENTED **Yes**` | JR-02 (line 277): *"now implemented and reported"* | **CONFIRMED CORRECT** |
| Was MP-04 **tested**? | S9 line 48: *"**Frontend only** … the Python API suite … is **NOT EXECUTED** on this host"* | not claimed | **CONFIRMED CORRECT (no over-claim)** |
| Was MP-04 **verified**? | S9 line 51: *"`VERIFIED` is not claimed for either work package"* | not claimed | **CONFIRMED CORRECT (no over-claim)** |
| Was MP-04 **ACCEPTED** by the PO? | S9 line 3: *"ISSUED — verification evidence, **not** accepted work"*; S9 line 48 `ACCEPTED **No**`; S9 line 51: *"Nothing in this report is `ACCEPTED`."* | never claimed; JR-02 classified "editorial + PO decision not reflected" | **CONFIRMED CORRECT** |
| Wording risk | S9 line 3 | §1.2 item 1, line 49: *"MP-23/MP-04 **shipped** as an implementation report"* | **PARTIALLY CORRECT — wording.** "Shipped" invites a delivery/acceptance reading that S9 line 3 forbids. **V-10** |

**The 25 November record is intact and unrewritten.** S5 line 22 carries `PO-05 | C — defer MP-04 and MP-26 | §2.4`
and line 359 keeps MP-04 in the `DEFERRED` table; the supersession is recorded in the *later* file (S6 line 20), never
applied backwards. The review's §2.3/§3.1 reading of that sequence is correct, and JR-18 is confirmed: neither document
under review mentions MP-04, MP-26 or MP-47 anywhere, and Architecture V1.1 §S line 1841 still lists voice-pack
configuration as *"untouched"*.

**The five states are never collapsed in the review.** Passing a review (§2.3), implementing (§2.3, JR-02), testing,
verifying and PO acceptance are kept apart throughout; the only slippage is the word "shipped" at line 49.

---

## 6. JR-01 … JR-25 verification matrix

**Register integrity, machine-verified.** §5 defines JR-01 → JR-09 (heading line 262), §6 JR-10 → JR-18 (line 362),
§7 JR-19 → JR-21 (line 456), §8 JR-22 → JR-25 (line 494); §9 holds **25 rows** (lines 565–589) with **25 distinct**
identifiers; occurrences of `JR-26` or higher = **0**; no identifier defined twice; no identifier missing from §9.
**CONFIRMED CORRECT.**

| JR | §9 row | Verdict | Evidence re-derived from primary sources |
|---|---|---|---|
| JR-01 | 565 | **CONFIRMED CORRECT** | §S 1835 (rename *deferred*) ✔ · §W.1 1982 (`D-7` `APPROVED`) ✔ · §U.2 1911 (`WPA-6` + `M-9a`) ✔ · §B.3 220 (`WPA-6` in sequence) ✔ — all four exact |
| JR-02 | 566 | **CONFIRMED CORRECT** | §S 1841 (*"untouched"*) ✔ · PO re-opening S6 19 ✔ · implementation S9 48 ✔ · neither document mentions MP-04/MP-47 ✔ |
| JR-03 | 567 | **PARTIALLY CORRECT** | (i) 1239 (`409` at step 2) ✔, (ii) 1289 (idempotent replay) ✔, 1958 (replay as acceptance) ✔, `M-1`…`M-9a` 1587–1596 hold **no** replay store ✔. (iii) misdescribes §G.6 — the index is on `staff_user_id` (858–861), and line 866 is the *"Why a partial index"* heading, not a predicate. **V-09**. Its PO component is absent from §10 → **V-03** |
| JR-04 | 568 | **CONFIRMED CORRECT** | 1589 (`M-3` → `WPA-7`, carrying `token_version` **and** the challenge table) ✔ · 1910 (`WPA-5` claims *"`M-3` (`token_version`)"*) ✔ · 220 (`WPA-5` precedes `WPA-7`) ✔ |
| JR-05 | 569 | **CONFIRMED CORRECT** (finding) | Withdrawal evidenced: §W.3 `B-8` 2046 (*"a ruling on each before the dependent package is **accepted**"*) against §U.2 1910/1913 ✔; §9 row labels it *"finding withdrawn, narrow point retained"* ✔ — but §11 R1 (line 701) re-lists `JR-05` unqualified. **V-11** |
| JR-06 | 570 | **CONFIRMED CORRECT** | Roadmap 55 (*"Do not deploy, publish, push, merge, commit…"*) ✔, 54 ✔, 62–64 ✔ · `.clinerules` §14 (30 Nov) and §15 (6 Dec) ✔ · roadmap dated **10 December 2026** (line 6) — later than both grants ✔ |
| JR-07 | 571 | **CONFIRMED CORRECT** | Roadmap 54 ✔ · `.clinerules` §13.5 ✔ · `M-1`…`M-9a` exist at 1587–1596 ✔ · stricter-rule clause = roadmap **line 66** ✔ |
| JR-08 | 572 | **CONFIRMED CORRECT** | 1285 (*"denied with `409`, audited"*) ✔ · `G-M5` 883 ✔ · audit steps 7–8 at 1247–1248 ✔ · 1259 (*"failure at any step rolls back the whole transaction"*) ✔ · 1958 tests the `409`, not its audit ✔ · `.clinerules` §3 denial rule ✔ |
| JR-09 | 573 | **CONFIRMED CORRECT** | 858–861 (`('org_admin','amsdp_admin')`) ✔ · 864 (*"predicate shape does not change"*) ✔ · 1595 (`('super_admin','org_admin')`) ✔ · `M-9a` 1596 ✔ · `D-8.1` open at 1990 ✔ |
| JR-10 | 574 | **CONFIRMED CORRECT** | No floor level in §C/§G.1/§G.4/§N.2 ✔ · BR 171–183 (no floor; departments/rooms optional) ✔ · BR 351–352 (*"must not be forced to configure a multi-level structure"*) ✔ · roadmap 75 ✔ |
| JR-11 | 575 | **CONFIRMED CORRECT** | §E 715 matrix carries one `assistant` column ✔ · §G.4 827 doctor assignment only ✔ · roadmap 95–96 (two distinct roles) ✔ |
| JR-12 | 576 | **CONFIRMED CORRECT** | §G.8 926 (membership holds `role`/`status` only) ✔ · §U.2 1909 (no effective-dating) ✔ · no `effective_from` anywhere in D1 ✔ · roadmap 99–100 ✔ |
| JR-13 | 577 | **CONFIRMED CORRECT** | §G.1 779 (`branch_id?`) ✔ · §G.4 820 (*"when set, is authoritative"* — optional) ✔ · roadmap 94 (branch mandatory) ✔ |
| JR-14 | 578 | **CONFIRMED CORRECT** | D1 310 (`facility_type` column) ✔ · 1241 (payload field) ✔ · no per-type level rules ✔ · roadmap 74–75 ✔ |
| JR-15 | 579 | **CONFIRMED CORRECT** | IAM §3.1 (heading 109): line 115 *"`OWNER-APPROVED`; explicitly **not** a principal"*, line 117 *"a principal is something that can hold authority"* ✔ · §S 1839 (patient portal deferred on that basis) ✔ · roadmap 91–96 lists Patient ✔ |
| JR-16 | 580 | **CONFIRMED CORRECT** | `G-I6` 815 ✔ · §V contains no operational-vs-clinical boundary test: WPA-6's tests (1779) and acceptance (1956) cover plane separation, tenant route and provisioning — not the operational/clinical boundary ✔ |
| JR-17 | 581 | **CONFIRMED CORRECT** | Roadmap 18 lists PO-04–06, PO-10–17, PO-21, PO-23, PO-25 (14 IDs) as "not yet recovered"; of those, **seven** were never allocated (PO-14/15/16/17/21/23/25 — S8 lines 27–35) and seven were recovered (S8 20–26) ✔ · roadmap 115 and 122 still demand verbatim wording ✔ |
| JR-18 | 582 | **CONFIRMED CORRECT** | S5 75 / S6 19–20 (supersession for MP-04 only) ✔ · S6 49 (MP-26 deferred) ✔ · S9 13–18 (MP-47 separate) ✔ · neither document mentions any of the three ✔ |
| JR-19 | 583 | **PARTIALLY CORRECT** | All four anchors verified: §N.2 1592 (*"after `WPA-5`"*), §N.3 1613 (`WPA-4 → WPA-5 → M-6 → WPA-7`), §U.2 1910 (`M-6` **inside** `WPA-5`), §W.1 1979 (`D-4` delivered by `WPA-4`, `WPA-7`) ✔. But *"three of the four readings cannot all be right"* (line 467) is imprecise: §N.2 and §N.3 agree (after `WPA-5`), §U.2 conflicts (inside `WPA-5`), and §W.1 places `M-6` **nowhere** — it assigns `D-4` to packages. The conflict is real; its size is two readings plus one non-placement. **V-08** |
| JR-20 | 584 | **CONFIRMED CORRECT** | §B.3 216 (*"Proceed with the thirteen packages"*) ✔ · roadmap 210–216 (Task 4 evidence, incl. *"PO authorization recorded for the first package only"*) ✔ · 229–236 (eight Task 5 packages) ✔ · 246 ✔ · Task 3 184–194 ✔ · D1 §C.1 line 268 route totals ✔ · §U.2 1905 ✔ |
| JR-21 | 585 | **CONFIRMED CORRECT** | §U.2 1916 (`test DB; deployment authority`) ✔ · `.clinerules` §15 standing deployment authority (6 Dec) ✔ · `B-1`/§13.5 still require approval for data acts ✔ |
| JR-22 | 586 | **CONFIRMED CORRECT** | Roadmap 340–353 contain exactly **twelve** numbered headings, none a governance/skills-compliance section ✔ · `.clinerules` §6 and §11 require one ✔ · precedence `.clinerules` §1 ✔ |
| JR-23 | 587 | **CONFIRMED CORRECT** | Roadmap 356–361 (five lifecycle labels) ✔ · `.clinerules` §7 (four evidence states) ✔ · orthogonal and unmapped ✔ · roadmap 362 (*"Never label a task 'PO ACCEPTED' yourself"*) ✔ |
| JR-24 | 588 | **PARTIALLY CORRECT** | Index 1540/1542/1555–1564 and 345 verified word-for-word ✔; roadmap index mentions = **0**, the only file in the folder with none ✔; index line 1563 confirms the folder is not an approved output location ✔. But *"a **fifth** file in that folder"* is wrong — **seven** `.md` files exist, four tabled, two referenced elsewhere, the roadmap the only unmentioned one. **V-04** |
| JR-25 | 589 | **CONFIRMED CORRECT (understated)** | D1 §B.1 178 ✔ · §W.1 1976–1983 ✔ · Docs Index 6969 (Revision 131, 2026-12-04, `D-1`…`D-8` for scheduling) ✔. A **third** collision the finding omits: S9 §0 uses `D-1`…`D-6` for MP-04 defects (lines 30–35). **V-14** |

**What the matrix establishes.** Of 25 findings: **21 CONFIRMED CORRECT**, **4 PARTIALLY CORRECT** (JR-03, JR-19,
JR-24, and JR-05 at its §11 restatement), **0 CONFIRMED ERROR as a finding**, and **0 UNVERIFIABLE at finding level** —
every JR anchor re-derived. Two findings carry a defect inside an otherwise sound body (JR-03(iii), JR-24's count);
one carries an over-strong inference (JR-19); none is withdrawn, invented, duplicated or unsupported.

**Where the defects actually are.** Not in the findings but in the report's *framing* layers: §12.7 and §11 R5
(approval status), §10/§9.1 (the missing JR-03 decision), §1.2/§1.3 (the route count) and a handful of cross-reference
and wording slips. §7 and §12 list them.

---

## 7. PD-1 … PD-8 question register

### 7.1 Completeness and isolation

`PD-1`…`PD-8` are each **defined once** (§10.2, lines 605–612, table at 615–625) and each appears on exactly one §9 row
as its origin. Counts per identifier across the whole report: every `PD-n` occurs at least twice (definition + §10
table) and none is referenced without being defined. `PD-9` occurrences: **0**. **CONFIRMED CORRECT.**

Each question is stated as a question, carries the finding that raised it, the consequence of getting it wrong, and
**no answer**. §10's introduction (line 601) says so explicitly and §13 repeats it (line 793). The *policy content* is
genuinely the Product Owner's: none of the eight can be settled by reading the codebase or the architecture.

### 7.2 Matrix

| PD | Question (paraphrased) | Raised by | Verdict | Why it is a PO question, not a technical one |
|---|---|---|---|---|
| PD-1 | Is a floor/room layer in the hierarchy a real operating requirement (and do org types differ in levels)? | JR-10, JR-14 | **CONFIRMED CORRECT** | BR 171–183 and 351–352 deliberately leave structure optional; the roadmap's floor (line 75) is product intent the code cannot adjudicate |
| PD-2 | Are Floor Assistant and Doctor Assistant two roles or one with assignment? | JR-11 | **CONFIRMED CORRECT (question); PARTIALLY CORRECT (framing)** | Roadmap 95–96 name two roles; §E 715 has one. Only the PO can merge or split a job role. But §10.2's *"cheaper design"* phrase leans — **V-15** |
| PD-3 | Must role changes be effective-dated with retained history? | JR-12 | **CONFIRMED CORRECT** | Roadmap 99–100 require scheduling of role changes; the architecture has no effective-dating. Data-retention policy is owner territory |
| PD-4 | Is the patient an actor or only a subject of records? | JR-15 | **CONFIRMED CORRECT** | Two `OWNER-APPROVED` statements conflict (roadmap 91–96 vs IAM §3.1 line 115); only the PO may resolve its own approvals |
| PD-5 | Which verification provider, and is verified contact a launch gate? | `T16`, `B-2`, §I.5 — not a §9 finding | **CONFIRMED CORRECT** | §I.5 specifies an adapter and no provider; `D-5.2` keeps mobile optional "until a provider exists". Whether MVP acceptance requires a verified contact detail is scope policy |
| PD-6 | May one person hold operational roles in two organisations at the same time? | §3.4, `G-I1` — not a §9 finding | **CONFIRMED CORRECT (registered honestly)** | `G-I1` states the rule; §D never ratifies it as a decision. Product policy |
| PD-7 | Where does the roadmap belong, and does the index register it? | JR-24 | **CONFIRMED CORRECT (question); factual basis partly wrong** | Placement is a §11 owner decision. The factual premise ("fifth file") is wrong — **V-04** |
| PD-8 | Is receptionist branch scope mandatory or optional? | JR-13 | **CONFIRMED CORRECT** | §G.1 779 makes it optional, §G.4 820 and roadmap 94 make it mandatory. Scope policy |

### 7.3 Does any `PD-n` smuggle in an answer?

Read adversarially, as §13's claim (*"none is a disguised recommendation"*) invites:

- **PD-2 carries a cost judgement, and says so.** Line 637–638 offers a *third* option — "one role whose scope is
  *data* (floor *or* doctor) rather than a role name" — and calls it "technically available and … the cheaper design",
  immediately adding "it is the PO's call". No question is answered and neither named option is recommended, so §13's
  claim holds in substance; but "cheaper" is a judgement inside a policy question. **V-12 (minor)**: attribute the cost
  observation to the review or drop it.
- **Every distinguishing cost or consequence is stated for both sides**, which is what makes seven of the eight clean.

### 7.4 The ninth question that should be in the register — and is not

**This is the most material defect in the joint review.** JR-03's §9 row (line 567) classifies the finding as
*"Proposed technical solution **+ one PO decision**"* and §5 (line 292) repeats it; §11 R4 (line 727) routes it *"to
R3/R4"*. But §10 contains **no** question about it, and §9.1's count of 7 new-PO-decision findings excludes JR-03.

| Aspect | Finding |
|---|---|
| Classified as needing a PO decision | Yes — JR-03 line 292, §9 line 567 |
| Registered as a `PD-n` | **No** |
| Counted in §9.1's "7" | **No** |
| Counted in §13's "eight new decisions" | **No** |
| Consequence | The PO is told there are eight questions; there are **nine**, and the ninth decides whether a `409` may be returned at step 2 or only at step 8 — which changes the response contract of a security-critical transaction |

The underlying question is genuine and policy-shaped: **when a request is refused on authority grounds during a step
that precedes the audit write, must the API defer the status code to the audited step (trading fail-fast for audit
completeness)?** `.clinerules` §3 says denials must be recorded; it does not say *when*. That is an owner decision, and
the review identified it but did not register it. **V-03.**

### 7.5 Cross-check against the architecture's own sub-decisions

The review keeps two sets apart and does so correctly: `D-1`…`D-8` (§10.1's *context*) are the **architecture rulings** —
each `APPROVED` (Architecture V1.1 line 178; table 1974–1983) — while `PD-1`…`PD-8` (§10.2) are **new product questions**.
The eight **open sub-decisions** §10.1 actually tabulates are the architecture's own, cited as "§W.1, lines 1990–1997",
which is **exactly right**: the table *"Open sub-decisions introduced by these rulings"* sits at 1988–1997 with rows
1990–1997. All eight identifiers (`D-8.1`, `D-8.2`, `D-5.1`, `D-5.2`, `D-6.1`, `D-7.1`, `D-7.2`, `I-2`) correspond
one-for-one to the architecture's rows with the same questions and the same blocking packages; the recommendations are
condensed but unaltered in substance (e.g. `D-8.1`: architecture *"**No** — `M-9` covers `org_admin` and `amsdp_admin`
only; a branch administrator is a work role"*, review *"No — `org_admin` and `amsdp_admin` only"*). No `D-x.y` is
invented, none is missing, and none is presented as answered. **CONFIRMED CORRECT.**

---

## 8. Architecture sub-decision matrix (`D-8.1`, `D-8.2`, `D-5.1`, `D-5.2`, `D-6.1`, `D-7.1`, `D-7.2`, `I-2`)

All eight were checked against the architecture's own table, not against the review's reproduction of it.

| ID | Arch row | Question (architecture's wording) | Architecture recommendation | Blocks | Review | Verdict |
|---|---|---|---|---|---|---|
| `D-8.1` | 1990 | Does a `branch_admin` count as a *managed* organisation role for `M-9`? | **No** — `M-9` covers `org_admin` and `amsdp_admin` only | `WPA-8` final predicate | §10.1 row 613; also why JR-09's second predicate is unresolved | **CONFIRMED CORRECT** |
| `D-8.2` | 1991 | Which identity artefact upgrades proofing beyond e-mail/mobile? | BMDC number for doctors; nothing general in the MVP | `WPA-7` scope | §10.1 row 614 | **CONFIRMED CORRECT** |
| `D-5.1` | 1992 | Is `staff_users.username` per-organisation or globally unique? | Stay global in this programme | `WPA-7` migration | §10.1 row 615 | **CONFIRMED CORRECT** |
| `D-5.2` | 1993 | Is mobile **required** or optional until a provider exists? | Optional; e-mail is the MVP channel | `WPA-7`, `WPA-13` | §10.1 row 616 | **CONFIRMED CORRECT** |
| `D-6.1` | 1994 | Refresh-token posture: re-login on expiry, or rotating refresh token? | Re-login in the MVP | `WPA-5` | §10.1 row 617 | **CONFIRMED CORRECT** |
| `D-7.1` | 1995 | Exact constant and label for `amsdp_admin` | As written in §K.5 | `WPA-6` | §10.1 row 618 | **CONFIRMED CORRECT** |
| `D-7.2` | 1996 | When `R-3` (alias removal) is scheduled | After one full token lifetime, evidenced | `WPA-6` | §10.1 row 619 | **CONFIRMED CORRECT** |
| `I-2` | 1997 | Separate platform username namespace from the tenant one? | Yes — separate table, separate uniqueness | `WPA-6` | §10.1 row 620 | **CONFIRMED CORRECT** |

**Three checks beyond identifier matching.**

1. **None of the eight has been silently answered.** Each remains open in the architecture at `4e1efe1`; the review
   restates them as open and answers none. Its §10.1 preamble (*"each already carries a recommendation and a named
   blocking package"*, line 607) is accurate, and its citation of `B-8` (line 2046) for their **timing** — a ruling
   before the dependent package is *accepted*, not before it is implemented — is exact.
2. **The `D-1`…`D-8` rulings are never misdescribed as open.** They are used only as settled context (§2.1, §3.3,
   JR-01, JR-10, JR-15) with their `APPROVED` status stated (line 13). Where a ruling and a document conflict the
   review treats the ruling as the decision and reports the document as unreconciled (JR-01, JR-02) — correct.
3. **The two sets are not conflated.** `D-8.1` is an architecture sub-decision *about* the `D-8` ruling; `PD-8` is a
   product question about receptionist scope. JR-13 → `PD-8` and JR-09 → `D-8.1` are separately and correctly routed.

**One structural observation (not an error).** `D-8.1` sits in §10.1 while JR-09's classification (line 573) calls the
finding *"Editorial + `D-8.1` open"* — so the PO's answer to `D-8.1` also settles part of a finding filed as editorial.
No correction needed; recorded so the PO is not surprised.

---

## 9. Arithmetic and cross-section consistency

Source: §9 register, lines 565–589 (25 rows); §9.1, lines 591–596; §13, lines 789–794. Recomputed independently.

### 9.1 Findings and priorities

| Quantity | Joint review | Recomputed | Verdict |
|---|---|---|---|
| Total findings | 25 | **25** (JR-01…JR-25, no gaps, no duplicates) | **CONFIRMED CORRECT** |
| Critical | 2 (`JR-10`, `JR-17`) | **2** (JR-10, JR-17) | **CONFIRMED CORRECT** |
| High | 11 | **11** (JR-01, 02, 03, 04, 06, 08, 11, 12, 15, 19, 24) | **CONFIRMED CORRECT** |
| Medium | 8 | **8** (JR-07, 09, 13, 14, 18, 20, 22, 25) | **CONFIRMED CORRECT** |
| Low | 4 | **4** (JR-05, 16, 21, 23) | **CONFIRMED CORRECT** |
| Sum | 25 | **25** | **CONFIRMED CORRECT** |

### 9.2 Classifications

| Quantity | Joint review | Recomputed — dominant class, the only rule that reproduces the totals | Verdict |
|---|---|---|---|
| New PO decision | 7 | **7** — JR-10, 11, 12, 13, 14, 15, 24 | **CONFIRMED CORRECT** |
| Existing PO decision not reflected | 4 | **4** — JR-02, 06, 17, 18 | **CONFIRMED CORRECT** |
| Proposed technical solution | 4 | **4** — JR-03, 04, 08, 16 | **CONFIRMED CORRECT** |
| Editorial | 10 | **10** — JR-01, 05, 07, 09, 19, 20, 21, 22, 23, 25 | **CONFIRMED CORRECT** |
| Sum | 25 | **25** | **CONFIRMED CORRECT** |

**The rule is unstated, and the omission is material.** Six rows carry a second classification (JR-02, JR-13 and JR-17
also editorial; JR-03 also a PO decision; JR-09 depends on `D-8.1`; JR-25 also a naming ruling). §9.1's note — *"a
finding may carry two classifications and is counted at its highest priority"* — explains the **priority** count, not
the **classification** count. Under the only rule that reproduces the totals (one bucket per finding, dominant class) the
figures are exact; under a component count "Editorial" would be **13** and "New PO decision" **8**. The totals are not
wrong; the method is undocumented, and JR-03's exclusion follows from the method rather than from a separate slip.
**V-03, V-15.**

### 9.3 Decisions

| Quantity | Joint review | Recomputed | Verdict |
|---|---|---|---|
| `PD` questions (§10.2) | 8 | **8** (PD-1…PD-8, each defined once; six trace to a finding, PD-5 to `T16`/`B-2`/§I.5 and PD-6 to §3.4/`G-I1`) | **CONFIRMED CORRECT** |
| `D-x.y` sub-decisions (§10.1) | 8 | **8** (architecture rows 1990–1997) | **CONFIRMED CORRECT** |
| §9.1 "new PO decision required: 7" | 7 | **7** findings — but **8 PD questions** exist, because PD-5 and PD-6 originate outside the §9 register | **CONFIRMED CORRECT — reconciliation missing** |
| §13 "eight new decisions requested" | 8 | **8** = PD-1…PD-8 | **CONFIRMED CORRECT** |
| Questions the PO actually has to answer | — | **9** PD questions (8 registered + JR-03's) **+** 8 sub-decisions | **V-03** |

The 7-versus-8 gap is **not** an arithmetic error: seven findings demand a new PO decision, while eight questions are
registered because PD-5 (`T16`, `B-2`, `G-I1`) and PD-6 (§3.4) are raised by the review's own matrix rather than by a
finding. But the report never says so, so a reader comparing §9.1
with §13 sees an unreconciled gap — and the gap closes in the **wrong direction**, because the one finding that demands
a decision beyond the seven (JR-03) is not registered at all.

### 9.4 Cross-section consistency

| Claim | §1 | §9 | §10 | §13 | Consistent? |
|---|---|---|---|---|---|
| 25 findings | — | 25 rows | — | "Twenty-five findings" | **Yes** |
| Architecture unapproved | "unapproved" (96) | — | PD-7 | — | **Yes in §1 — contradicted by §11 R5 and §12.7. V-01/V-02** |
| Roadmap PREPARATION ONLY, not ratified | — | JR-17 | — | — | **Yes** (§12.7 line 782 also correct) |
| Nothing approved or accepted by this review | 95–97 | §9 footnote | 601 | 793–794 | **Yes** |
| 8 PD questions, none answered | — | — | 8 rows | "eight new decisions" | **Yes — but 9 exist. V-03** |
| 2 critical, 11 high | — | 9.1 | — | — | **Yes** |
| Nothing requires an implementation change now | 95–97 | 595 | — | 813–815 | **Yes** |
| MP-04 re-opened for MP-04 only | §2.3 | JR-02, JR-18 | — | — | **Yes** |

**Arithmetic verdict.** Every count in §9.1 is correct; both decision sets are complete as tabulated; the priority
distribution is exact. The only faults are the undocumented counting rule (§9.2) and the unregistered JR-03 question
(§7.4) — the latter being the one place where a wrong total masks a missing decision.

---

## 10. R1 … R6 correction-sequence coverage

§11 (lines 696–737) is an *order of record corrections* offered to the PO, explicitly not an approval and not a work
order. Checked for completeness of coverage, for correct pairing of each finding with its step, and for dead ends.

### 10.1 Coverage

| Step | Findings / decisions assigned | Count | Verdict |
|---|---|---|---|
| R1 — no-decision corrections | JR-01, JR-05, JR-07, JR-09, JR-19, JR-20, JR-21, JR-22, JR-23, JR-25 | 10 | **CONFIRMED** — all ten are editorial-stale or citation corrections; the step ordering instruction (JR-19 before JR-09) is correct and well reasoned |
| R2 — PO decisions already taken | JR-02, JR-06, JR-17, JR-18 | 4 | **CONFIRMED** — matches §9.1's "existing PO decision not reflected: 4" exactly; the "JR-17 before any roadmap task" condition is right |
| R3 — rulings on the architecture sub-decisions | `D-8.1`, `D-8.2`, `D-5.1`, `D-5.2`, `D-6.1`, `D-7.1`, `D-7.2`, `I-2` | 8 | **CONFIRMED** — the set is complete and matches architecture rows 1990–1997; `B-8` correctly cited as gating acceptance, not implementation |
| R4 — rulings on `PD-1`…`PD-8`, then the architecture extension | PD-1…PD-8 (six from JR-10…JR-15; PD-5 from `T16`/`B-2`/§I.5; PD-6 from §3.4) | 8 | **PARTIALLY CORRECT** — the eight registered questions are all assigned, but **JR-03's policy question has no place here** (see 10.2) |
| R5 — smallest technical corrections | JR-04, JR-08, JR-16, and the **replay half** of JR-03 | 4 | **PARTIALLY CORRECT** — the right technical set is assigned to the right step; the *"already approved in principle"* justification is false (**V-02**), and JR-03's other half is unassigned |
| R6 — the two acts the review did not perform | JR-24 (`PD-7` ruling, then ratification or migration) | 1 | **CONFIRMED** — correctly placed last, and the reason given is sound (migrating before correcting would move an uncorrected document) |

**Coverage arithmetic.** 10 + 4 + 6 + 4 + 1 = **25 findings placed**, with **JR-03 placed only in half**. Every other
finding has exactly one home; no finding is placed twice; no step assigns work to a finding that does not exist.

### 10.2 The dead end: JR-03's policy half

R5 closes with: *"The **policy** half of `JR-03` — refuse or replay — is a `PD-n`-class question and goes to R3/R4, not
here."* But **R3 is the architecture sub-decision set and R4 is `PD-1`…`PD-8`** — neither contains JR-03's question, and
no `PD-n` row describes it. The instruction therefore points a correction at a step that has nothing to receive it.

This is decisive corroboration of **V-03**, and it is not a reading of the review's intent: the review itself calls the
question *"a `PD-n`-class question"* (line 726) while its own `PD-n` register does not contain it. **A correction step
cannot be executed against a question that was never written down.** Two minimal repairs are available to the PO —
register the question as `PD-9` and assign it to R4, or reclassify JR-03 as technical-only and record the refusal
policy as an assumption — but the choice between them is not this verification's to make.

### 10.3 Sequencing and scope integrity

- **No step re-opens an owner-controlled document.** Verified against `.clinerules` §11's read-only list: R1–R6 touch
  only Architecture V1.1, the roadmap, and a possible future V1.2. **CONFIRMED CORRECT.**
- **No step withdraws a PO decision.** R2 restates four decisions without reopening any; R3/R4 ask for rulings, they do
  not revoke one. **CONFIRMED CORRECT.**
- **No step proposes a V1.2 outline**, and §11.1 says so explicitly — consistent with R4's *"only after these rulings
  can Architecture V1.2 express…"*, which names a dependency rather than a plan. **CONFIRMED CORRECT.**
- **One ordering tension.** R1's preamble says its items *"need no PO ruling and no new information"*, yet it includes
  **JR-09**, whose second predicate cannot be finalised until `D-8.1` is ruled in R3, and **JR-05**, a finding the report
  elsewhere records as withdrawn. The edits R1 envisages are still possible (state the predicate as pending `D-8.1`;
  note the withdrawal), so the step is not blocked — but the preamble overstates. **V-13 (editorial).**
- **R4's grouping claim** — that PD-1, PD-2, PD-3 and PD-8 share *"one decision-shape … what a role is scoped to"* — is
  a judgement, not a fact: PD-1 includes per-organisation-type level rules, which is a hierarchy question as much as a
  role-scope one. Offered as a grouping to help the PO; recorded here so it is not mistaken for a finding. No correction.

---

## 11. Cross-reference integrity and static-fact checks

### 11.1 Internal cross-references

All ~60 internal references (`§n`, `§n.m`, "line N", `JR-nn`, `PD-n`, `D-x.y`, `R1`–`R6`) were followed to their target.
**Four do not resolve as written:**

| Reference | Asserts | Actual | Severity | Correction |
|---|---|---|---|---|
| Line 88, *"(§12.3)"* | the static facts live in §12.3 | they are in **§12.2** (*"Static re-verification performed"*, line 751); §12.3 is *"What was **not** verified"* | minor | **V-06** |
| Line 462–463, *"the three places where the graph and the prose disagree"* | §7 contains three graph-vs-prose conflicts | JR-19 is graph-vs-prose; JR-20 is two registers (**register-vs-register**); JR-21 is a stale blocker (**prose-vs-`.clinerules`**) | minor | **V-07** |
| Line 5 (title block) and line 13 | Architecture V1.1 `AWAITING PO APPROVAL` | correct | — | — |
| §5 JR-03 line 292 + §9 line 567 + line 726 | one new PO decision | no `PD-n` exists | **material** | **V-03** |

Everything else resolves: every `JR-nn` cited in §1–§4, §10, §11 and §13 exists in §5–§8; every `PD-n` cited exists in
§10.2; every `D-x.y` cited exists in the architecture at the line given; every "line N" reference that carries a quotation
is accurate. **The reference apparatus is in good order apart from the four items above.**

### 11.2 Anchor accuracy

Thirty-five load-bearing anchors were re-opened and compared word-for-word. Thirty-one were **exact** (including all
eleven roadmap anchors in JR-06/07/10–17/22–23, all six §U.2/§W.1 anchors in JR-01/04/19/21/25, the §G.6 and §N.2 anchors
in JR-09, and the BR/IAM anchors in JR-10/JR-15). Four were **inexact**:

1. **JR-03(iii)** — §G.6's index is on `staff_user_id` (858–861); line 866 is the *"Why a partial index"* heading, not the
   verified-mobile/e-mail predicate the finding describes. **V-09.**
2. **JR-19** — §W.1 does not place `M-6` at all. **V-08.**
3. **JR-24** — the folder holds seven files, not five. **V-04.**
4. **Line 88** — §12.3 for §12.2. **V-06.**

This is a materially better result than the review's own §12.4 anticipates (*"Reading-instrument gaps, disclosed"*), and
it means the review's findings rest on anchors that survive independent re-derivation.

### 11.3 Static facts (§12.2, line 751–753)

| Claim | Method used here | Result | Verdict |
|---|---|---|---|
| **168** route decorators in `backend/` | Reproduced the architecture's own per-module basis (§C.1 lines 274–285, 36 files) with `@<obj>.<get\|post\|put\|patch\|delete>(`, excluding `tests/`, `alembic/`, `__pycache__`; then recomputed the write/read split | **172** total (92 write / 80 read); **35 of 36 per-file counts identical to the architecture's**; the sole difference is `organization/doctor_name_announcement.py` = **7** routes (architecture records **3**), and the architecture's own list sums to **168** | **CONFIRMED ERROR in the review** — 168 is not stale by accident, it is stale by four routes in one file. **V-05** |
| **23** Alembic revisions | `Get-ChildItem backend/alembic/versions/*.py` (excluding `__init__`) | **23** | **CONFIRMED CORRECT** |
| `staff_users.organization_id` `NOT NULL` | `backend/common/models.py` lines 198–205 | column declared `nullable=False` | **CONFIRMED CORRECT** |

The two claims that matter for the review's broader conclusion — that the Alembic chain count is current and that the
tenant key is mandatory — hold. The route count does not: **168 was correct when Architecture V1.1 was written and is no
longer correct**, and the review presents it as evidence *against* staleness. The four-route delta is localised to the
announcement-configuration module, which is the surface MP-04 re-opened — so the error runs in the opposite direction to
the review's own findings and, if anything, strengthens `JR-01`/`JR-02`. **V-05** affects the report's confidence
statement (§1.3 item 10, line 87), not its 25 findings.

### 11.4 Governance compliance of this verification

Per `.clinerules` §6, stated plainly:

- **Governing documents applied:** `.clinerules` §1 (precedence), §3 (non-negotiables), §6, §7 (evidence standard),
  §11 and §12 (documentation), §13 (environment) — this task is documentation and verification only; **§14/§15 were not
  exercised** (nothing was committed, pushed or deployed).
- **Skills:** **none installed in this workspace** (§5 registry: verified empty). No skill was used and none is claimed.
  The work used the project's own governance documents, as §4 prescribes for the documentation domain.
- **Non-negotiables honoured:** no secret read, quoted or written; nothing deleted or overwritten; **one file created,
  none edited**; no database touched; no service called; no test suite executed; no Git state changed.
- **Evidence standard (§7):** this report makes no `IMPLEMENTED`, `TESTED`, `VERIFIED` or `ACCEPTED` claim about the
  product. It claims only that specified assertions were checked against specified files at a specified revision.
- **Limitations, stated rather than hidden:** §14.

---

## 12. Correction register — `V-01` … `V-15`

Every correction below is **local, minimal and optional**. This report applies none of them (§15). Each is written so the
Product Owner can accept it, reject it, or hand it back; nothing here requires the joint review to be rewritten.

### 12.1 Material corrections (four)

| ID | Location | The review says | The evidence shows | Minimal correction |
|---|---|---|---|---|
| **V-01** | §12.7, line 781 | *"Architecture V1.1 remains `APPROVED` as the Product Owner approved it"* | No such approval exists anywhere in `docs/`. Architecture V1.1's own header says `REVISED · AWAITING PO APPROVAL OF THE ARCHITECTURE` (line 24); the roadmap says the baseline is not finally ratified (19, 372); the review's own line 96 says *"remains **unapproved**"* | Replace with: *"Architecture V1.1 remains `REVISED · AWAITING PO APPROVAL`; nothing here approves or accepts it."* |
| **V-02** | §11 R5, line 725 | *"These are design corrections inside a document the PO has already approved in principle"* | Same absence as V-01. R5's four technical corrections are proposed, not authorised; `JR-04`, `JR-08` and `JR-16` each change owner-visible architecture content | Drop the clause. The corrections remain valid proposals; the justification is what fails |
| **V-03** | §5 line 292, §9 row 567, §11 R5 line 726, §9.1 line 592, §13 line 793 | One new PO decision is required for `JR-03` (refuse vs replay on a replayed provisioning request) | No `PD-n` in §10.2 describes it; §9.1 counts 7 and §13 says *"eight"* — so the PO is told eight questions exist while **nine** do. R5 routes it *"to R3/R4"*, but R3 is the eight sub-decisions and R4 is `PD-1`…`PD-8`; neither contains it | Register it as **`PD-9`** and assign it to R4, or reclassify `JR-03` as technical-only and record the refusal policy as an explicit assumption |
| **V-05** | §1.3 item 10, lines 87–88; §12.2 lines 751–753 | *"The static facts this review could re-check still hold at `4e1efe1`: **168** route decorators… the architecture's counts are not stale"* | The architecture's own per-module basis (§C.1 274–285) sums to 168, but `organization/doctor_name_announcement.py` now has **7** routes against the recorded **3**. Tree total at `4e1efe1` = **172** (92 write / 80 read). The architecture *is* stale — by four routes, in the announcement module MP-04 re-opened | State **172** and note the +4 with its source file; or delete the sentence. The Alembic (23) and `NOT NULL` claims stay |

**Why V-01/V-02/V-03 matter more than their count suggests.** Each tells the Product Owner something false about the state
of his own approvals — that the architecture is approved (twice), and that eight questions await him when nine do. A
reader who trusts either statement under-scopes his next decision. All three are single-sentence repairs.

### 12.2 Minor corrections (eight)

| ID | Location | The review says | The evidence shows | Severity |
|---|---|---|---|---|
| **V-04** | §6 `JR-24`, line 522 | the roadmap is *"a fifth file"* in `docs/chatgpt/` | **seven** `.md` files exist: four tabled (1555–1558), two referenced elsewhere in the index, one — the roadmap — mentioned **nowhere**. The finding's substance is confirmed and strengthened; its arithmetic is wrong | minor |
| **V-06** | line 88 | the static facts are in *"(§12.3)"* | they are in **§12.2** (line 751); §12.3 is *"What was **not** verified"* — which makes the mis-citation actively misleading, since it points at a disclaimer | minor |
| **V-07** | lines 462–463 | *"the three places where the graph and the prose disagree"* | only `JR-19` is graph-vs-prose; `JR-20` is register-vs-register and `JR-21` is prose-vs-`.clinerules` | minor |
| **V-08** | §7, line 467 | *"Three of the four readings cannot all be right"* | §N.2 and §N.3 agree (*after* `WPA-5`); §U.2 conflicts (*inside* `WPA-5`); §W.1 does not place `M-6` at all — it assigns `D-4` to packages. Two readings conflict, one is a non-placement | minor |
| **V-09** | §5 `JR-03`(iii) | §G.6's index predicates on verified mobile/e-mail at line 866 | the index is on `staff_user_id` (858–861); line 866 is the *"Why a partial index"* heading. The finding's point survives; its anchor does not | minor |
| **V-10** | §1.2 item 1, line 49 | *"MP-23/MP-04 **shipped** as an implementation report"* | S9 line 3 says *"ISSUED — verification evidence, **not** accepted work"*. "Shipped" invites a delivery reading the source forbids — the one place the review's five-state discipline slips | minor |
| **V-11** | §11 R1, line 701 | R1 re-lists `JR-05` among findings needing *"no PO ruling"* | §9 row 569 records `JR-05` as *"finding withdrawn, narrow point retained"*; R1 drops the qualification, so a withdrawn finding reappears as live | minor |
| **V-15** | §9.1 (591–596), §9.2 (355–371) | classification totals (7 / 4 / 4 / 10) | The totals are exact **only** under an unstated rule — one bucket per finding, *dominant* class. Under a component count "Editorial" is 13 and "New PO decision" 8. The rule must be stated, or JR-03's exclusion looks arbitrary | minor |

### 12.3 Editorial corrections (three)

| ID | Location | The review says | The evidence shows | Severity |
|---|---|---|---|---|
| **V-12** | §10.2 `PD-2`, lines 637–638 | presents a third option and calls it *"the cheaper design"*, then *"it is the PO's call"* | No question is answered and neither named option is recommended, so §13's *"none is a disguised recommendation"* holds in substance — but a cost judgement sits inside a policy question | editorial |
| **V-13** | §11 R1 preamble, line 702 | its items *"need no PO ruling and no new information"* | `JR-09` cannot be finalised until `D-8.1` is ruled in R3, and `JR-05` is a finding the report elsewhere records as withdrawn. Both edits remain possible; the preamble overstates | editorial |
| **V-14** | §8 `JR-25`, lines 536–540 | *"two unrelated decision sets share the identifiers `D-1` … `D-8`"* | There are **three**: D1 §B.1 (178) and §W.1 (1976–1983) are the review's two; the Docs Index at 6969 records `D-1`…`D-8` for *scheduling decisions* (Revision 131, 2026-12-04); and the MP-04 implementation report (S9 §0, lines 30–35) uses `D-1`…`D-6` for its own defect list. The finding is right and larger than it says | editorial |

### 12.4 Checked and found sound (no correction)

Recorded so the register is not read as exhaustive of everything examined:

- **`§1.1`(i), *"two of its own sections contradict the rulings it records"*** — vague in wording (§S and §W.1 are the
  two), but supportable: §S 1835 calls the rename deferred while §W.1 1982 records `D-7` as `APPROVED`. Not a defect.
- **The 7-versus-8 decision gap** (§9.1 vs §13) — arithmetically correct on both sides once PD-5/PD-6's independent origin
  is known; only the reconciliation is missing (§9.3 above). Not an error.
- **Horizontal rules inside `§6`/`§10`** (lines 401, 653) — formatting, not content.
- **The `JR` register itself** — 25 identifiers, defined once each, no orphans, no `JR-26`.
- **The review's five-state discipline, `.clinerules` citation, owner-decision preservation and stop statement** — all
  confirmed correct (§4, §5, §6, §10.3 above).

---

## 13. Questions for the Product Owner — restated, **not answered**

This section transcribes; it does not decide. **Nothing below has been answered by this verification**, and no answer
should be inferred from anything written above.

### 13.1 The eight registered questions (`PD-1` … `PD-8`)

| ID | Question, as registered by the review | Origin | Status here |
|---|---|---|---|
| `PD-1` | Does the hierarchy have a floor level, and are levels per-organisation-type? | `JR-14` | **UNANSWERED** |
| `PD-2` | Are Floor Assistant and Doctor Assistant one role or two — and what does each see? | `JR-11` | **UNANSWERED** |
| `PD-3` | Is effective-dated role change in MVP scope; is a recorded reassignment enough for now? | `JR-12` | **UNANSWERED** |
| `PD-4` | May a patient hold an account, against IAM §3.1's *"explicitly not a principal"*? | `JR-15` | **UNANSWERED** |
| `PD-5` | Which verification provider, and is a verified contact detail a launch gate? | `T16`, `B-2`, §I.5 | **UNANSWERED** |
| `PD-6` | May one person hold operational roles in two organisations at once? | §3.4, `G-I1` | **UNANSWERED** |
| `PD-7` | Is `docs/chatgpt/` a ratified home for planning documents, or must the roadmap move? | `JR-24` | **UNANSWERED** |
| `PD-8` | Must a receptionist membership carry a branch? | `JR-13` | **UNANSWERED** |

### 13.2 The ninth question — **registered by no one** (**V-03**)

> **`PD-9` (proposed) — when a self-service provisioning submission is replayed with an identical idempotency key, does
> the system refuse it, or acknowledge it without re-executing?**

The review states that this needs a PO decision (`JR-03`, line 292), counts it outside its own total (§9.1 says 7), and
routes it to two steps that do not contain it (line 726). The joint review's §13 tells the Product Owner *"eight new
decisions"* are requested; the true figure is **nine** until this is registered or reclassified. **UNANSWERED.**

### 13.3 The eight architecture sub-decisions (rulings, not new findings)

`D-8.1`, `D-8.2`, `D-5.1`, `D-5.2`, `D-6.1`, `D-7.1`, `D-7.2`, `I-2` — as listed at Architecture V1.1 lines 1990–1997 and
reproduced in §8 of this report. All **OPEN**; `B-8` (line 2046) requires a ruling on each before the dependent package is
**accepted**, and `B-8` does not block implementation. **None answered here.**

### 13.4 What the Product Owner is being asked to do, in order

1. Decide whether to accept the joint review **as-is** (its 25 findings stand; the 15 corrections are optional).
2. If accepting any of V-01, V-02, V-03, V-05, decide which — these four change what the document tells him about his own
   approvals, questions and codebase state.
3. Answer, defer or decline `PD-1`…`PD-8` **and the ninth question**, and the eight sub-decisions.
4. Only then consider correction steps R1–R6, and only then `PD-7`'s ratification-or-migration act.

**This verification recommends none of these steps and performs none of them.**

---

## 14. What this report does not do, and what it could not verify

### 14.1 It does not

| Prohibited act | Status |
|---|---|
| Correct, edit, move or rewrite the joint review | **Not done.** The joint review is byte-identical to the file read at the start (`docs/po-recovery/AMSDP-ARCHITECTURE-ROADMAP-JOINT-REVIEW-REPORT.md`), and remains untracked, unmodified |
| Apply any of `V-01` … `V-15` | **Not done.** They are proposals for the Product Owner only |
| Edit Architecture V1.1, the roadmap, the Docs Index, `.clinerules` or any other document | **Not done.** One file was created; no existing file was edited |
| Answer, choose or steer any `PD-n` or `D-x.y` question | **Not done** (§13.1–13.3 are transcriptions) |
| Begin `WPA-1`, or any roadmap package | **Not done** |
| Commit, stage, push, deploy, restart a service, run a migration, seed or touch a database | **Not done** (§14.4 records the Git state as evidence) |
| Approve, accept, ratify or withdraw anything | **Not done.** Architecture V1.1 remains `REVISED · AWAITING PO APPROVAL`; the roadmap remains `PREPARATION ONLY`, not ratified |

### 14.2 It could not verify

- **Any runtime behaviour.** No service was called, no container inspected, no API exercised, no browser driven. Every
  statement here is a document or source-file reading at revision `4e1efe1`.
- **Database state** — table existence, row counts, `alembic_version`, whether the development database matches the 23
  revision files. Reading migration *files* is not evidence of an applied migration.
- **Test outcomes.** No suite was run, so nothing here is `TESTED`; the review's own `NOT EXECUTED` disclosures (S9 48)
  were accepted as disclosed, not re-run.
- **Architecture V1.1 §C.2's table arithmetic** (32 tables / 23 with `organization_id` / 9 without) — the *reasoning* was
  read and is internally coherent, but the counts were not recomputed from `models.py`.
- **`§M.1`'s package contents, `§V`'s acceptance-criteria completeness, and `§K`/`§Q`/`§R`/`§H`** beyond the anchors the 25
  findings cite. Sections the review itself read only by targeted search were treated the same way here.
- **Whether the four added routes in `organization/doctor_name_announcement.py` are the MP-04 work.** The delta and its
  file are measured facts; the attribution to MP-04 is a **labelled inference** from the module's subject matter and the
  26 November re-opening.
- **That 168 was correct when Architecture V1.1 was written.** Inferred, strongly, from 35 of 36 per-file counts matching
  exactly; not proven from the document's own history.

### 14.3 Method and its limits

- Read-only, whole-file where small, targeted ranges where large. Line numbers refer to the files **as they stand at
  `4e1efe1`** and will drift if either document is corrected — which is exactly what R1–R6 would do.
- Counting was scripted (Python over `backend/`), not eyeballed; the script's rule is stated in §11.3 so it can be re-run
  and contested.
- Where the review and a primary source disagreed, the primary source is cited and the review is the thing reported as
  wrong. No disagreement was resolved by preferring the review's account.
- Nothing in the review was taken on trust because it "sounds right": 35 anchors, 25 findings, 16 decision entries,
  6 sections of arithmetic and 3 static facts were each re-derived.

### 14.4 Git state at the end of this task (evidence, not intent)

```
branch:  hackathon-mvp
HEAD:    4e1efe16bdb1df350d9a4b34d9f8ab0ac487727a
last:    4e1efe1 2026-12-10 09:00:26 +0600  docs(wpa-0): record the published SHA 700b506 …
status:  16 pre-existing entries (4 modified `frontend/` files, 12 untracked paths) — unchanged
         + docs/po-recovery/AMSDP-JOINT-REVIEW-REPORT-VERIFICATION-01.md  ← the only new file
staged:  nothing
```

`docs/po-recovery/` was already an untracked directory containing the joint review and the PO-RESTORE-01 report; this
report joins it and changes neither. **Nothing was staged, committed, pushed or deployed.**

---

## 15. Stop statement

**This verification is complete and stops here.**

- **Verdict on the joint review:** the 25 findings are **sound** — 21 confirmed correct, 4 partially correct in their
  framing or arithmetic, **0 confirmed error as a finding**, 0 unverifiable at finding level. The four material defects
  (`V-01`, `V-02`, `V-03`, `V-05`) are in what the report tells the Product Owner about his own approvals, his own
  question count, and the codebase's freshness — not in the architecture or roadmap analysis itself.
- **Verdict on the two documents under review:** Architecture V1.1 remains **unapproved** and its counts are **stale by
  four routes**; the roadmap remains **materially out of date** and the `WPA-1` gate is **untouched**. Both conclusions
  are restated from the review, not newly decided here.
- **Corrections proposed:** 15 (`V-01`…`V-15`), of which 4 material, 8 minor, 3 editorial. **None applied.**
- **Questions restated:** 8 registered (`PD-1`…`PD-8`), **1 unregistered** (`PD-9`, proposed), 8 architecture
  sub-decisions. **None answered.**
- **Files created:** one — `docs/po-recovery/AMSDP-JOINT-REVIEW-REPORT-VERIFICATION-01.md`. Files edited: **none**.
- **Awaiting:** a Product Owner decision on whether to accept the joint review, on the four material corrections, and on
  the questions themselves. No further action will be taken until that decision is recorded.

*Evidence standard reference (`.clinerules` §7): this report's claims are **VERIFIED** only in the narrow sense that each
cited assertion was re-derived from the named primary artefact in this session. It makes no product claim at any evidence
level, and it neither grants nor implies any acceptance.*
