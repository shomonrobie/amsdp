# AMSDP — Product Owner Decision Recovery Report (`AMSDP-PO-RESTORE-01`)

> **Task ID:** `AMSDP-PO-RESTORE-01`
> **Version:** 1.0 · **Date:** 9 December 2026
> **Status:** **READ-ONLY RETRIEVAL REPORT.** AMSDP was not changed by this task. The only file created is this report; no existing file was edited, moved, renamed or deleted.
> **Authorisation:** search, inspection and reporting only. No code, test, configuration, SQL, migration, database, deployment, publication or Git-history change was made, and none is authorised by this task.
> **Workspace searched:** `E:\amsdp` (Windows workstation) · branch `hackathon-mvp` · HEAD `4e1efe16bdb1df350d9a4b34d9f8ab0ac487727a`
> **Repository of record also inspected, read-only, over the existing SSH access:** `shomonrobie@192.168.68.108:~/amsdp` · branch `hackathon-mvp` · HEAD `90a081fb171e0d5bf826dc6b1bf767b2506e1b1d`
> **Evidence standard applied:** `.clinerules` §7 — IMPLEMENTED / TESTED / VERIFIED / ACCEPTED; plus `VERIFIED` / `PARTIAL` / `CONFLICTED` / `NOT FOUND` as this task requires.
> **Placement:** written to `docs/po-recovery/` exactly as the task specified. The deviation from `.clinerules` §11 that this creates is recorded in §10.

---

## 1. Executive summary and search outcome

**Outcome: `PARTIALLY RESTORED`.** Seven of the fourteen requested decision IDs were recovered with their original wording and recorded disposition, in full, from the project's own decision record. Seven do not exist anywhere in this project.

| Requested ID | Status | Governing source |
|---|---|---|
| **PO-04** | `VERIFIED` | `docs/decisions/AMSDP_Owner_Decisions_25_November_2026_V1.0.md` §2.3 (line 67) |
| **PO-05** | `VERIFIED`, and `CONFLICTED` in part — superseded 26 Nov 2026 for MP-04 only | 25 Nov record §2.4 (line 75); `docs/decisions/AMSDP_Owner_Decisions_26_November_2026_V1.0.md` line 20 |
| **PO-06** | `VERIFIED` | 25 Nov record §2.5 (line 82) |
| **PO-10** | `VERIFIED` | 25 Nov record §2.9 (line 168) |
| **PO-11** | `VERIFIED` | 25 Nov record §2.10 (line 178) |
| **PO-12** | `VERIFIED` | 25 Nov record §2.11 (line 195) |
| **PO-13** | `VERIFIED` | Audit Amendment A-2 §15.1 (`docs/audit/AMSDP_Requirements_Reconciliation_and_Implementation_Gap_Audit_V1.0.md:778`), approved 2026-11-24 |
| **PO-14** | `NOT FOUND` | — |
| **PO-15** | `NOT FOUND` | — |
| **PO-16** | `NOT FOUND` | — |
| **PO-17** | `NOT FOUND` | — |
| **PO-21** | `NOT FOUND` | — |
| **PO-23** | `NOT FOUND` | — |
| **PO-25** | `NOT FOUND` | — |

**Finding 1 — the `PO-nn` namespace ends at PO-13.** A token histogram over the whole tree (`git grep -ohE 'PO-[0-9]+'`) returns exactly `PO-01 … PO-13` and nothing higher, on **both** the Windows workstation and the Ubuntu repository of record. The project's own audit states the boundary in words: *"The decision list in §11.2 therefore reads **PO-01 … PO-13** as of this amendment; PO-01 … PO-12 are unchanged."* (`docs/audit/AMSDP_Requirements_Reconciliation_and_Implementation_Gap_Audit_V1.0.md:751`).

**Finding 2 — there is no consolidated "PO decision register" document to restore from.** AMSDP records Product Owner decisions as **per-date files in `docs/decisions/`**, and derives consolidated *status* in the work-package register and in Docs Index annexes. The canonical location is `docs/decisions/`. This report therefore identifies that location and **creates no competing register**.

**Finding 3 — IDs 14–17, 21, 23 and 25 have no trace in this project's history.** Searches covered 702 commits reachable from all refs, 126 unreachable (dangling) commits, 134 ref objects including 129 Cline checkpoint refs, the entire working tree including untracked files and a 13.3 MB test log, the editor's own Cline task store, and the Ubuntu repository of record. Every one returned zero occurrences — including in content that was later deleted.

**Finding 4 — one conflict, chronological, not arbitrated here.** PO-05 was decided on 25 November (defer MP-04 and MP-26) and then **superseded for MP-04 only** on 26 November (MP-04 Option B — re-open and implement). Both texts are preserved in §5.2 and §6; this report does not choose a winner.

**Excluded false positive.** The only bare `PO-1`, `PO-2`, `PO-3` strings in the tree are in `ai_factory/docs/agent-rules/emissions-provenance.md:34,54,36` — CarbonTally's unrelated ratified decisions, which `.clinerules` §1 and §11 place outside AMSDP product scope. They are not AMSDP decision IDs and are not reported as such.

---

## 2. Search scope and methods

### 2.1 What was in scope

1. The complete `E:\amsdp` working tree: `docs/`, `ai_factory/`, `backend/`, `frontend/`, `scripts/`, `_tools/`, `runs/`, `var/`, `.github/`, `.clinerules` — **tracked and untracked**, excluding only `node_modules/`, `.next/`, `.venv/` and `.git/` object storage.
2. Git history of the Windows clone: all reachable refs, all remote refs, all tags, the 129 `refs/cline/checkpoints/*` refs, `refs/agents/*`, and every unreachable object reported by `git fsck`.
3. The Cline task store on this machine (the editor's own conversation/task logs): `%APPDATA%\Code\User\globalStorage\saoudrizwan.claude-dev\tasks`.
4. The Ubuntu repository of record, read-only over the established SSH access — the same greps, its full `docs/` tree including untracked files, and its own history.
5. Adjacent identifier namespaces, to test whether the requested IDs were mis-remembered rather than missing: `POD-nn`, `D-nn`, `Q-n`, `O-nn`, `P-DRS-n`, `B-nn`, `R-nn`, `F-nn`, `GAP-nn`.

### 2.2 Methods and commands actually executed

| # | Method | Command (abridged, as run) | Coverage | Result |
|---|---|---|---|---|
| 1 | Token histogram | `git grep -ohE 'PO-[0-9]+' -- .` then group/count | whole tracked tree, Windows | **PO-01 … PO-13 only**; highest = PO-13 |
| 2 | Per-ID occurrence counts | `git grep -ohE 'PO-04' \| Measure-Object` (occurrences), plus `git grep -c "PO-04\b" -- .` (matching lines per file) for each requested ID | whole tracked tree | PO-04: 80 · PO-05: 63 · PO-06: 46 · PO-10: 86 · PO-11: 39 · PO-12: 53 · PO-13: 130 occurrences · **PO-14/15/16/17/21/23/25: 0 files, 0 hits** |
| 3 | Variant regex | `git grep -nE 'PO[-_# ]?0?(1[4-7]|2[1-5])([^0-9]|$)'` and `'PO ?#?2[0-9]\|PO-?2[0-9]'` | tracked docs, `.clinerules` | **0** |
| 4 | Whole-tree content scan | `Get-ChildItem -Recurse -File -Include *.md,*.txt,*.json,*.js,*.mjs,*.py,*.yml,*.yaml,*.html,*.css,*.csv,*.log,*.sql,*.toml,*.ini,*.cfg \| Select-String -Pattern 'PO[^\w]{0,3}0?(1[4-7]\|2[1-5])([^0-9]\|$)' -List` | **every** file type above, **untracked included**, no size floor — includes `var/w7_backend_full.txt` (13,287,974 B) | `files_with_match = 0` |
| 5 | History pickaxe | `git log --all --oneline -S'PO-14' -- .` and `-S'PO-21'` (and the rest individually) | **702 commits**, all refs — catches added-then-deleted text | **0 commits** |
| 6 | Every ref's tree | `git for-each-ref --format='%(objectname)' refs/cline refs/agents refs/tags refs/remotes` → 134 objects → `git grep -l -E 'PO-(1[4-7]\|2[135])\b' <objects>` | 129 Cline checkpoints + agents + tags + remotes | **0** |
| 7 | Dangling history | `git fsck --unreachable --no-reflogs` → **126 unreachable commits** → same grep | history no ref points at | **0** |
| 8 | Cline task store | `Select-String` over every `*.json` under the `.claude-dev/tasks` store (2 task directories present) | this machine's agent transcripts | **0** |
| 9 | Host of record | `ssh shomonrobie@192.168.68.108 "cd ~/amsdp && git grep -l -E 'PO-(1[4-7]\|2[135])([^0-9]\|$)'"` + `ls docs/decisions` + `ls docs/qwaiting` + pickaxe | host at `90a081f`, including its untracked docs | **NO_TRACKED_HITS**; same histogram PO-01…PO-13; same 10 files in `docs/decisions/` |
| 10 | Namespace neighbours | `git grep -ohE 'POD-[0-9]+'` grouped; `D-01…D-12` register read | `docs/` | `POD-1 … POD-12`; `D-01 … D-12`. **Neither namespace reaches 14 either** |

### 2.3 What could **not** be searched — the material limit on `NOT FOUND`

These are the only places a PO-14…PO-17 / PO-21 / PO-23 / PO-25 record could still exist, and none of them is reachable from this workspace:

1. Any register the Product Owner holds **outside both repositories** — an e-mail thread, chat/ChatGPT conversation, spreadsheet, Word document, whiteboard photograph or paper record.
2. The GitHub web UI / API (issues, pull-request discussions, review comments) — no API token was available to this task, and using one was not authorised.
3. Another machine, virtual machine or workspace not covered by §2.1.

A `NOT FOUND` verdict therefore means **"not present in this project's repository, history, tooling state or host of record"** — not "the Product Owner never decided anything under those numbers".

---

## 3. Candidate source inventory and authority assessment

Every candidate source found, with its type, version, Git provenance and authority. Sizes and line counts were measured in this task, not remembered.

| # | Exact path | Source type | Size / lines | Version · date | Git (last commit touching it) | Complete or partial | Authority assessment |
|---|---|---|---|---|---|---|---|
| S1 | `docs/decisions/AMSDP_Owner_Decisions_25_November_2026_V1.0.md` | **Canonical decision record** | 24,622 B / 377 L | V1.0 · 25 Nov 2026 (+ Addendum A-1, same day) | `6fa7e6f` · 2026-11-25 | Complete for PO-01, PO-03…PO-12 | **AUTHORITATIVE.** Its own line 5: *"Status: **DECISION RECORD — approved by the Product Owner in writing on 25 November 2026.**"* `docs/governance/AMSDP_Docs_Index_V1.0.md:2097` calls it *"the authoritative record of what the Product Owner approved … and what was not approved"*. Superseded **in part only** (PO-05 / MP-04, by S4) |
| S2 | `docs/implementation/AMSDP_Product_Owner_Decision_Pack_V1.0.md` | Decision **request** (not a record) | 99,460 B / 1,127 L | V1.0 · 25 Nov 2026 | `c0fc448` · 2026-11-25 | Complete | Line 5: *"**DECISION REQUEST — nothing in this document is approved, decided or authorised.**"* Authoritative only for the **question and option wording** it put to the owner, and for the response-sheet lines the owner answered |
| S3 | `docs/audit/AMSDP_Requirements_Reconciliation_and_Implementation_Gap_Audit_V1.0.md` | Audit with decision requests (§11.2), Amendments A-1 (§14) and A-2 (§15) | 102,386 B / 924 L | V1.0 · last touched 25 Nov 2026 | `232d103` · 2026-11-25 | Complete | **Origin of the ID namespace.** §11.2 lines 536–608 raise PO-01…PO-12; §14.7 lines 741–751 add **PO-13** and state the list "reads PO-01 … PO-13"; §15.1 line 778 records **PO-13 APPROVED** on 2026-11-24 |
| S4 | `docs/decisions/AMSDP_Owner_Decisions_26_November_2026_V1.0.md` | Decision record (narrow) | 11,482 B / 152 L | V1.0 · 26 Nov 2026 | `62b2fac` · 2026-11-26 | Complete for MP-23, MP-04, PO-05 | **AUTHORITATIVE and LATER, for three items only.** Line 5–7: *"Supersedes, for the items named below only: PO-05 …"*; line 20 records *"PO-05 — **SUPERSEDED for MP-04**"* |
| S5 | `docs/decisions/AMSDP_Owner_Decisions_2_December_2026_V1.0.md` | Decision record (narrow) | 9,322 B / 132 L | V1.0 · 2 Dec 2026 | `7835150` · 2026-12-03 | Complete for its own three items | **Latest decision-record file in `docs/decisions/`**, but a **different namespace** (`P-DRS-1`, `P-DRS-2`, `P-DRS-3`). Silent on every `PO-nn` ID |
| S6 | `docs/decisions/AMSDP_Owner_Decisions_Q1_Q6_V1.0.md` | Decision record (older series) | 9,800 B / 201 L | V1.0 · 13 Nov 2026 | `ff92558` · 2026-11-13 | Complete for Q-1…Q-6 | Authoritative for the **Q-n** namespace only; no `PO-nn` ID |
| S7 | `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` | Execution register with a consolidated decision-state table | 939,167 B / 9,897 L | V1.0 · last touched 10 Dec 2026 | `4e1efe1` · 2026-12-10 | Complete as a status summary | **Derivative.** Lines 374–393, headed as the state that replaces the §7 table, list PO-01…PO-12 as CLOSED / SUPERSEDED / CLOSED-as-approach. It cites the records; it does not create decisions |
| S8 | `docs/governance/AMSDP_Docs_Index_V1.0.md` | Navigation index with per-revision decision annexes | 916,514 B / 9,109 L | Rev 169 · last touched 10 Dec 2026 | `4e1efe1` · 2026-12-10 | Complete as an index | **Derivative but dispositive for provenance:** line 2097 names S1 "the authoritative record"; lines 1721–1740 record the PO-13 approval; lines 1303 / 2255 / 2343 record S4's revisions |
| S9 | `docs/AMSDP_UI_UX_Blueprint_Structured_Assessment_V1.0.md` §15 | A section titled *"Product-owner decision register"* | 53,572 B / 767 L | V1.0 · 6 Nov 2026 | `eb87cac` · 2026-11-06 | Complete for its own scope | **Not a PO-nn register.** Its IDs are `D-01 … D-12` (line 684 onward), and line 686 states the decisions *"should be recorded … They are not assumed to be approved by this assessment."* Read and excluded |
| S10 | `docs/chatgpt/AMSDP_Master_Implementation_Programme_Task_List_V1.0.md` §4 | Programme task list with an owner-decision section | 117,875 B / 884 L | V1.0 · last touched 2 Dec 2026 | `b40160f` · 2026-12-02 | Complete for its own scope | **Not a register.** §4 (line 766) is instruction — *"Maintain an Owner Decision Register in the task report"* — and its only PO references are PO-04 (line 405), PO-07 (525, 711, 844), PO-10 (845) and PO-13 (275) |
| S11 | `docs/decisions/AMSDP_MP-46_Denial_Capability_Decision_Request_V1.0.md` | Narrow decision request | 18,173 B | V1.0 | — | Complete | Corroborates PO-13: line 66 records *"Origin: **PO-13**, decided and approved by the Product Owner on **2026-11-24**"* |
| S12 | `ai_factory/docs/agent-rules/emissions-provenance.md` | CarbonTally agent rules (out of AMSDP scope) | — | — | — | — | **EXCLUDED.** Its `PO-1`, `PO-2`, `PO-3` (lines 34, 54, 36) are CarbonTally decisions. `.clinerules` §1 and §11 keep this library outside AMSDP product documentation |

**No consolidated `PO-nn` register exists.** Searching `docs/` for *product owner decision register*, *PO decision register*, *decision ledger* and *decision register* returns S9, S10 and the `DR-nn` register inside `docs/implementation/QUE-006_MASTER_IMPLEMENTATION_PLAN.md` §2 — three registers in three other namespaces, and none of them a `PO-nn` register.

---

## 4. Latest authoritative source identification

**Answer.** For the `PO-nn` series there is no register file. The **latest authoritative record** is:

> `docs/decisions/AMSDP_Owner_Decisions_25_November_2026_V1.0.md` (V1.0, 25 November 2026; commit `6fa7e6f`), read together with **its own Addendum A-1** (same day, append-only, §11 lines 305–377) and **`docs/decisions/AMSDP_Owner_Decisions_26_November_2026_V1.0.md`** (26 November 2026; commit `62b2fac`), which supersedes it **only** for MP-23, MP-04 and PO-05's MP-04 clause.

**Why that file and not a newer one.** Four candidates are newer by timestamp and none of them governs a `PO-nn` decision:

| Candidate | Newer? | Why it is **not** selected as the authoritative register |
|---|---|---|
| S7 `plan/AMSDP_Work_Package_Execution_Register_V1.0.md` (10 Dec 2026) | Yes | **Derivative.** Its lines 374–393 table is introduced as *"the state that replaces"* the earlier gate table; every row cites a decision record. A status summary cannot supply verbatim decision wording |
| S8 `governance/AMSDP_Docs_Index_V1.0.md` (Rev 169, 10 Dec 2026) | Yes | **Derivative.** It is the navigation index; line 2097 explicitly *points at* S1 as "the authoritative record" rather than duplicating it |
| S5 `decisions/AMSDP_Owner_Decisions_2_December_2026_V1.0.md` (2 Dec 2026) | Yes | **Different namespace.** It records `P-DRS-1`, `P-DRS-2`, `P-DRS-3` only and does not mention any `PO-nn` ID |
| S2 `implementation/AMSDP_Product_Owner_Decision_Pack_V1.0.md` | No (same day, earlier) | **A request, not a record.** Its line 5 states that nothing in it is approved, decided or authorised |

**Where the namespace ends, in evidence.**

1. Token histogram on the Windows clone: `PO-01 … PO-13`, highest `PO-13` (§2.2 row 1).
2. The project's own words: *"The decision list in §11.2 therefore reads **PO-01 … PO-13** as of this amendment; PO-01 … PO-12 are unchanged."* — `docs/audit/AMSDP_Requirements_Reconciliation_and_Implementation_Gap_Audit_V1.0.md:751`.
3. **PO-13** is the highest ID and it is **APPROVED**: audit Amendment A-2 §15.1, line 778 — *"Full-featured Multi-display DQDS — **APPROVED** … **not to be deferred or treated as optional**"*, corroborated by `docs/governance/AMSDP_Docs_Index_V1.0.md:1727` and `docs/decisions/AMSDP_MP-46_Denial_Capability_Decision_Request_V1.0.md:66` (*"decided and approved by the Product Owner on **2026-11-24**"*).
4. **Corroboration on the host of record**, which is *ahead* of the Windows clone (`90a081f` vs `4e1efe1`) and therefore contains later work: the same histogram, `PO-01 … PO-13`; `git log --all -S'PO-14'` and `-S'PO-21'` empty; the same ten files in `docs/decisions/`; no new decision register in its untracked `docs/qwaiting/`.

**An authority observation for the Product Owner (not a finding about content).** Unlike PO-01 … PO-12, **PO-13 has no dedicated file in `docs/decisions/`** — its approval is recorded inside an audit amendment (§15.1) plus two derivative annexes. It is therefore the one restored decision whose record sits in the audit tier rather than the decision-record tier. Nothing was changed to correct this; it is reported for the PO's decision.

---

## 5. Per-identifier recovery

Every quotation below is copied from the file and line cited. Nothing is paraphrased as if it were verbatim, and nothing is reconstructed. Where a decision exists in two forms (the pack's card-level response line and its consolidated response-sheet row), **both** are given and the record's own choice is stated.

Sources are cited by the identifiers assigned in §3: **S1** = 25 Nov decision record, **S2** = 25 Nov decision pack (the request), **S3** = the gap audit, **S4** = 26 Nov decision record, **S7** = work-package register, **S8** = Docs Index.

### 5.1 PO-04 — Overbooking, priority and subscription

| Field | Recovered content |
|---|---|
| **PO ID** | `PO-04` |
| **Original decision title** | *"**PO-04 — Assign phases to overbooking, priority and subscription, or defer them formally.**"* (S3, line 556) · card form: *"PO-04 — Overbooking, priority and subscription: phase them or defer them"* (S2, line 233) · record heading: *"PO-04 — Priority and overbooking authorised, sequenced"* (S1, line 67) |
| **Original question / requirement** | *"Statement: three approved obligations have no phase and no code."* (S3, line 557). Expanded in the card: *"Three obligations are written into the Business Rules as approved behaviour, have no phase, and have no code. The product currently **claims** them by publishing the rules, and cannot deliver any of them."* (S2, line 237) |
| **Options considered** | **At raise time (S3, line 558):** *"Options: (a) overbooking and priority into the post-demo P1 band, subscription deferred; (b) all three post-demo; (c) all three deferred."* **In the card (S2, lines 263–265):** *"**B** — All three post-demo, including subscription … **C** — All three deferred … **D** — Priority before the demo"* — Option A being the recommendation (S2, lines 251–257) |
| **Recorded PO selection** | **Option A.** Record table: *"**PO-04** — A — overbooking + priority are P1 after the first clean rehearsal — §2.3"* (S1, line 21). Quoted answer: *"PO-04: Approve Option A — overbooking and priority are P1 after the first clean rehearsal (MP-09 → MP-13 → MP-14 → MP-15); subscription deferred"* (S1, line 69) — identical to the response-sheet row the owner answered (S2, line 921) |
| **Conditions / notes** | *"**Authorised, not started.** The gate is the *first clean rehearsal*, which has not happened; the order is fixed at MP-09 → MP-13 → MP-14 → MP-15. Moving MP-13 before MP-09 would be a change to this decision."* (S1, lines 71–73). Subscription's deferral is governed by PO-07: *"no agent may read PO-04 as authorising a subscription surface"* (S1, line 95) |
| **Decision date / context** | Approved **25 November 2026** (S1, line 5 — *"DECISION RECORD — approved by the Product Owner in writing on 25 November 2026"*); request issued the same day (S2, commit `c0fc448`). Consolidated state: *"**PO-04** — **CLOSED** — MP-09 → MP-13 → MP-14 → MP-15 authorised **after the first clean rehearsal**, which has not yet happened; the order is fixed"* (S7, line 378) |
| **Source evidence** | `docs/decisions/AMSDP_Owner_Decisions_25_November_2026_V1.0.md`: lines 21, 67–73 (commit `6fa7e6f`, 2026-11-25) · `docs/implementation/AMSDP_Product_Owner_Decision_Pack_V1.0.md`: lines 233–286, response sheet line 921 (commit `c0fc448`) · `docs/audit/AMSDP_Requirements_Reconciliation_and_Implementation_Gap_Audit_V1.0.md`: lines 556–560 (commit `232d103`) · `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md`: line 378 |
| **Confidence** | **`VERIFIED`** |

### 5.2 PO-05 — W3 voice-pack admin UI and W5 distribution API — `CONFLICTED` in part

| Field | Recovered content |
|---|---|
| **PO ID** | `PO-05` |
| **Original decision title** | *"**PO-05 — Authorise the W3 voice-pack admin UI and the W5 distribution API.**"* (S3, line 562) · card form: *"PO-05 — Authorise, narrow, or drop the W3 voice-pack admin UI and the W5 distribution API"* (S2, line 288) · record heading: *"PO-05 — MP-04 and MP-26 deferred"* (S1, line 75) |
| **Original question / requirement** | *"Statement: voice packs are configurable only by API today; the agent still fetches packs itself."* (S3, line 563) |
| **Options considered** | **At raise time (S3, line 564):** *"Options: (a) authorise both; (b) authorise W3 only; (c) defer both until the voice programme resumes."* **In the card (S2, lines 317–318):** *"**A** — Authorise both … **B** — Authorise W3 only"* — Option C being the recommendation (S2, lines 307–311) |
| **Recorded PO selection (25 Nov)** | **Option C.** Record table: *"**PO-05** — C — defer MP-04 and MP-26 — §2.4"* (S1, line 22). Quoted answer: *"PO-05: Approve Option C — defer MP-04 and MP-26; re-open W3 on the stated trigger"* (S1, line 77) — identical to the response-sheet row (S2, line 922) |
| **Conditions / notes (25 Nov)** | *"The trigger is stated in the decision pack §3.4 and is not restated here, so the two cannot drift apart. Both tasks stay in the deferred band; neither may be started opportunistically."* (S1, lines 79–80). The trigger itself (S2, lines 307–311): *"Defer **MP-04** and **MP-26** for the Hackathon Version, and record the trigger that would reverse it: authorise W3 when someone other than the engineer must publish or retire a pack, or when MP-03 has been exercised on hardware and the voice feature is judged worth administrative polish. Keep W5 deferred until the voice programme resumes at all"* |
| **Later supersession (26 Nov)** | *"**PO-05** — **SUPERSEDED for MP-04** — The 25 November deferral (PO-05: Approve Option C — defer MP-04 and MP-26) no longer applies to MP-04. **MP-26 remains deferred** — this record does not re-open it"* (S4, line 20). The replacing decision: *"**MP-04** — **Option B — re-open and implement the complete approved administration UI scope**"* (S4, line 19) |
| **Decision date / context** | 25 November 2026 (S1) → superseded in part **26 November 2026** (S4, commit `62b2fac`, whose lines 5–7 state it supersedes PO-05 in S1 §2.4 "for the items named below only"). Consolidated state: *"**PO-05** — **SUPERSEDED for MP-04 (26 Nov 2026)**"* (S7, line 379) |
| **Source evidence** | `docs/decisions/AMSDP_Owner_Decisions_25_November_2026_V1.0.md`: lines 22, 75–80 · `docs/implementation/AMSDP_Product_Owner_Decision_Pack_V1.0.md`: lines 288–336, response sheet line 922 · `docs/audit/AMSDP_Requirements_Reconciliation_and_Implementation_Gap_Audit_V1.0.md`: lines 562–566 · `docs/decisions/AMSDP_Owner_Decisions_26_November_2026_V1.0.md`: lines 5–7, 19–20 |
| **Confidence** | **`VERIFIED`** for both texts; **`CONFLICTED`** as a single current outcome — the 25 Nov deferral still governs **MP-26** and no longer governs **MP-04**. Both versions are preserved verbatim; §6 gives the chronology; this report does **not** choose a winner |

### 5.3 PO-06 — Classification of the Blueprint Analytics Specification

| Field | Recovered content |
|---|---|
| **PO ID** | `PO-06` |
| **Original decision title** | *"**PO-06 — Classify the Blueprint Analytics Specification.**"* (S3, line 568) · card form: *"PO-06 — Classify the Blueprint Analytics Specification"* (S2, line 339) · record heading: *"PO-06 — Analytics deferred, specification recorded as not approved"* (S1, line 82) |
| **Original question / requirement** | *"Statement: 17 acceptance criteria, 7 wireframes and 7 open product decisions, none approved."* (S3, line 569). Card form (S2, line 343): *"The decision is not "do you want analytics"; it is "what is this document, and is any of it in the Hackathon Version"."* |
| **Options considered** | **At raise time (S3, line 570):** *"Options: (a) approve the specification with its open decisions resolved; (b) approve metrics but not wireframes; (c) leave unapproved and unbuilt."* **In the card (S2, lines 366–367):** *"**A** — Approve V1.1 with the configuration model … **B** — Approve metrics only, not wireframes"* — Option C being the recommendation (S2, lines 358–360) |
| **Recorded PO selection** | **Option C.** Record table: *"**PO-06** — C — MP-27 stays deferred; Analytics Specification **not approved** — §2.5"* (S1, line 23). Quoted answer: *"PO-06: Approve Option C — MP-27 stays deferred; the Analytics Specification is recorded as not approved; V1.1 on resumption"* (S1, line 84) — identical to the response-sheet row (S2, line 923) |
| **Conditions / notes** | *"`docs/AMSDP_Complete_ASCII_UI_UX_Blueprint.md`'s 17-criterion Analytics Specification is therefore **not an approved requirement**, and no acceptance claim may cite it. MP-27 remains deferred and unestimated (pack §7, **M-1**)."* (S1, lines 86–88) |
| **Decision date / context** | Approved **25 November 2026** (S1). Consolidated state: *"**PO-06** — **CLOSED** — MP-27 stays deferred; the 17-criterion Analytics Specification is recorded as **not approved**"* (S7, line 380) |
| **Source evidence** | `docs/decisions/AMSDP_Owner_Decisions_25_November_2026_V1.0.md`: lines 23, 82–88 · `docs/implementation/AMSDP_Product_Owner_Decision_Pack_V1.0.md`: lines 339–385, response sheet line 923 · `docs/audit/AMSDP_Requirements_Reconciliation_and_Implementation_Gap_Audit_V1.0.md`: lines 568–572 |
| **Confidence** | **`VERIFIED`** |

### 5.4 PO-10 — PostgreSQL exposure and how the host is administered

| Field | Recovered content |
|---|---|
| **PO ID** | `PO-10` |
| **Original decision title** | *"**PO-10 — Infrastructure exposure.**"* (S3, line 592) · card form: *"PO-10 — PostgreSQL exposure and how the host is administered"* (S2, line 547) · record heading: *"PO-10 — PostgreSQL exposure and host administration: approach approved"* (S1, line 168) |
| **Original question / requirement** | *"Statement: PostgreSQL is published on `0.0.0.0:5433` and there is no SSH listener on the host."* (S3, line 593). Card form (S2, line 551): *"That is the worst of both: the database is exposed to the LAN while the host has no secure administrative path — and that missing path is why **B-4** cannot be closed"* |
| **Options considered** | **At raise time (S3, line 594):** *"Options: (a) bind to `127.0.0.1` and use a tunnel; (b) firewall the port to named addresses; (c) accept the exposure."* **In the card (S2, lines 577–578):** *"**B** — Firewall the port to named addresses … **C** — Accept the exposure"* — Option A+ (loopback **and** key-only SSH in one window) being the recommendation (S2, lines 565–571) |
| **Recorded PO selection** | **Option A+.** Record table: *"**PO-10** — A+ — loopback binding **and** key-only SSH, one window — §2.9 — approach approved, **not executed**"* (S1, line 27). Quoted answer: *"PO-10: Approve Option A+ — bind PostgreSQL to 127.0.0.1 and enable key-only SSH on the deployment host in one window; then run the MP-01 read on the host and return the output."* (S1, line 170) — the record quotes the substantive card block (S2, lines 587–589), not the shorter sheet row (S2, line 927: *"Approve Option A+ — bind PostgreSQL to 127.0.0.1 **and** key-only SSH, one window"*) |
| **Conditions / notes** | *"The **approach** is approved. It is **not executed**: the brief requires a planned maintenance window and forbids disrupting live services, and this workstation has no administrative path to the host. The executable plan — exact steps, rollback, verification and the B-4 read — is `docs/deployment/AMSDP_PostgreSQL_Exposure_and_Host_Access_Plan_V1.0.md`. **The `:5433` LAN exposure remains open until that window runs.**"* (S1, lines 172–176) |
| **Decision date / context** | Approved **25 November 2026** (S1). Consolidated state: *"**PO-10** — **CLOSED as an approach; execution pending** … **The `:5433` exposure is still open** — no step was executed"* (S7, line 384) |
| **Observation from this task (not part of the decision)** | The premise "no SSH listener" has since changed: `.clinerules` §13.1 records SSH from Windows to the host as *"configured and working"* (owner-confirmed 2026-11-30), while §13.2 records the loopback-binding decision itself as still open ("PO-10 decision", approved approach, not executed). The decision's **execution** state is therefore unchanged; only its access premise moved. Nothing was executed or changed by this report |
| **Source evidence** | `docs/decisions/AMSDP_Owner_Decisions_25_November_2026_V1.0.md`: lines 27, 168–176 · `docs/implementation/AMSDP_Product_Owner_Decision_Pack_V1.0.md`: lines 547–597, response sheet line 927 · `docs/audit/AMSDP_Requirements_Reconciliation_and_Implementation_Gap_Audit_V1.0.md`: lines 592–596 |
| **Confidence** | **`VERIFIED`** |

### 5.5 PO-11 — The doctor ↔ branch contract

| Field | Recovered content |
|---|---|
| **PO ID** | `PO-11` |
| **Original decision title** | *"**PO-11 — The D-1/D-2 doctor-branch contract.**"* (S3, line 598) · card form: *"PO-11 — The doctor ↔ branch contract"* (S2, line 601) · record heading: *"PO-11 — The doctor ↔ branch contract is ratified"* (S1, line 178) |
| **Original question / requirement** | *"Statement: whether a doctor record is branch-scoped for visibility or organisation-scoped with branch-level assignment remains unresolved; current behaviour is fail-closed and therefore safe, but incomplete."* (S3, line 599) |
| **Options considered** | **At raise time (S3, line 600):** *"Options: (a) branch-scoped visibility with org-level assignment; (b) fully org-scoped; (c) keep current behaviour and document it."* **In the card (S2, lines 627–628):** *"**B** — Fully organisation-scoped visibility … **C** — Keep current behaviour, document nothing"* — Option A being the recommendation (S2, lines 619–621) |
| **Recorded PO selection** | **Option A.** Record table: *"**PO-11** — A — ratify the implemented doctor ↔ branch contract — §2.10"* (S1, line 28). Quoted answer: *"PO-11: Approve Option A — ratify the implemented doctor/branch contract"* (S1, line 180) — the sheet row adds the five ratified statements (S2, lines 637–640) |
| **Conditions / notes** | The ratified statement, verbatim from the record's table (S1, lines 184–188): doctor record *"**Organisation-scoped.** `organization_id` required, **no `branch_id` column**"*; branch membership *"A separate assignment (`DoctorBranch`), unique on `(doctor_id, branch_id)`, carrying room, fee override, status and `is_primary`, with a partial unique index enforcing **exactly one primary per doctor**"*; visibility *"Organisation-scoped for organisation administrators; branch-filtered for branch-scoped users"*; out-of-scope access *"Fails closed with a **non-disclosing 404**"*; tenant key *"`organization_id`, unchanged. **No second tenant column** is introduced by this ratification"*. Recording note (S1, lines 190–193): *"No code change and no migration … **Explicitly not decided:** whether a doctor may hold two concurrent rooms — Q-6 (c) reserved that for the room-scoped numbering design, and it stays open."* |
| **Decision date / context** | Approved **25 November 2026** (S1). Consolidated state: *"**PO-11** — **CLOSED** — Doctor ↔ branch contract ratified (decision record §2.10); no code, no migration"* (S7, line 385) |
| **Source evidence** | `docs/decisions/AMSDP_Owner_Decisions_25_November_2026_V1.0.md`: lines 28, 178–193 · `docs/implementation/AMSDP_Product_Owner_Decision_Pack_V1.0.md`: lines 601–647, response sheet line 928 · `docs/audit/AMSDP_Requirements_Reconciliation_and_Implementation_Gap_Audit_V1.0.md`: lines 598–602 |
| **Confidence** | **`VERIFIED`** |

### 5.6 PO-12 — Feature-key scheme

| Field | Recovered content |
|---|---|
| **PO ID** | `PO-12` |
| **Original decision title** | *"**PO-12 — Approve a feature-key scheme.**"* (S3, line 604) · card form: *"PO-12 — Approve a feature-key scheme"* (S2, line 651) · record heading: *"PO-12 — `F-nn` adopted as the stable feature key"* (S1, line 195) |
| **Original question / requirement** | *"Statement: without stable per-feature identifiers, traceability decays; this audit's `F-nn` keys are local and will not survive the next document revision."* (S3, line 605) |
| **Options considered** | **At raise time (S3, line 606):** *"Options: (a) adopt `F-nn` formally in V2.6; (b) adopt a module-based scheme (`MOD-FAM-nnn`); (c) leave traceability manual."* **In the card (S2, lines 677–678):** *"**B** — Module-based scheme (`MOD-FAM-nnn`) … **C** — Leave traceability manual"* — Option A being the recommendation (S2, lines 669–671) |
| **Recorded PO selection** | **Option A.** Record table: *"**PO-12** — A — adopt `F-nn` with a published feature-key register — §2.11"* (S1, line 29). Quoted answer: *"PO-12: Approve Option A — adopt F-nn as the stable feature-key scheme, published as a feature-key register mapping key -> BR section -> V2.5 family -> catalogue ID -> MP task"* (S1, line 197) — identical to the sheet row apart from the arrow glyphs (S2, line 929) |
| **Conditions / notes** | *"Published as `docs/plan/AMSDP_Feature_Key_Register_V1.0.md`. The approved catalogue's own IDs (`ORG-001`, `QUE-006`, `SYM-001`, …) are **not renamed**; they become one column of the register. Any future re-keying must carry a mapping table."* (S1, lines 199–201) |
| **Decision date / context** | Approved **25 November 2026** (S1). Consolidated state: *"**PO-12** — **CLOSED** — `plan/AMSDP_Feature_Key_Register_V1.0.md` — 26 `F-nn` keys, catalogue IDs unchanged"* (S7, line 386) |
| **Source evidence** | `docs/decisions/AMSDP_Owner_Decisions_25_November_2026_V1.0.md`: lines 29, 195–201 · `docs/implementation/AMSDP_Product_Owner_Decision_Pack_V1.0.md`: lines 651–695, response sheet line 929 · `docs/audit/AMSDP_Requirements_Reconciliation_and_Implementation_Gap_Audit_V1.0.md`: lines 604–608 |
| **Confidence** | **`VERIFIED`** |

### 5.7 PO-13 — Ratification of multi-display DQDS as Hackathon Version scope

**Status: the highest ID in the series, and APPROVED.** It has no file in `docs/decisions/`; its request and disposition are recorded in the audit's Amendment A-2.

**The request, verbatim** — `docs/audit/AMSDP_Requirements_Reconciliation_and_Implementation_Gap_Audit_V1.0.md` §14.7, lines 743–749:

> *"A statement, not a question the agent may answer:"*
>
> > **PO-13 — ratify multi-display DQDS as Hackathon Version scope, and its boundary.**
> > The owner's instruction of 2026-11-24 and PQV §B.6 place **basic** multi-display configuration (display registry, per-display queue scope, per-display language, admin surface) in Phase 3 with Phase 6 demonstration. V2.x §25.4 defers **advanced** multi-display management, and BR §33's closing sentence calls multi-display later-phase.
> > *Decision needed:* confirm the minimum in `AMSDP_Multi_Display_DQDS_Functional_Specification_V1.0.md` §5 (MD-01…MD-12) as the hackathon obligation, confirm §6 (D-01…D-12) as out of scope, and authorise **MP-35** to start.
> > *Blocks:* MP-35, MP-36, MP-37, MP-38, MP-39, MP-40. Until decided, nothing in the specification may be built.
> > *Recorded in:* plan V1.1 §4 (gate table) and specification §9.4.

| Field | Recovered content |
|---|---|
| **PO ID** | `PO-13` |
| **Original decision title** | *"PO-13 — ratify multi-display DQDS as Hackathon Version scope, and its boundary."* (S3, line 745) |
| **Original question / requirement** | The *"Decision needed"* sentence quoted above (S3, line 747) |
| **Options considered** | Not an options list. The request is framed as *"A statement, not a question the agent may answer"* (S3, line 743) — the owner issued a decision, not a multiple-choice answer |
| **Recorded PO selection** | **APPROVED.** Disposition table (S3, line 778): *"**PO-13** — *Full-featured Multi-display DQDS* — **APPROVED**; multiple independently configured displays per branch, targeting by branch/doctor/department/room/queue, configurable BN/EN, server-side filtering and org/branch isolation, refresh on change, TV-scale typography, token plus doctor/room, estimate-labelled waiting time, token-only payloads, facility-controlled public fields, read-only access, admin configuration with audit; **not to be deferred or treated as optional**"* |
| **Conditions / notes** | Effect recorded (S3, line 778): *"Multi-display DQDS is **required Hackathon scope** (Phase 3 + Phase 6 demonstration). GAP-28 is no longer a scope question but a delivery gap, and it widens from "no registry" to the full MD-01…MD-19 set"*. Administrative annex (S8, lines 1721–1730): requirement set extended **MD-13…MD-19** with **AC-15…AC-22** and tasks **MP-41…MP-46** |
| **Decision date / context** | **2026-11-24** — confirmed thrice: S3 line 770 (*"Amendment A-2 — Product Owner decisions PO-13 / PO-02 / MP-06 (2026-11-24)"*), S8 line 1721 (same heading), and S11 line 66 (*"decided and approved by the Product Owner on **2026-11-24**"*) |
| **Source evidence** | `docs/audit/AMSDP_Requirements_Reconciliation_and_Implementation_Gap_Audit_V1.0.md`: lines 741–751 (request), 770–781 (Amendment A-2), 778 (disposition) · `docs/governance/AMSDP_Docs_Index_V1.0.md`: lines 1721–1730 · `docs/decisions/AMSDP_MP-46_Denial_Capability_Decision_Request_V1.0.md`: line 66 |
| **Confidence** | **`VERIFIED`** for the request and the disposition text. **Observation:** the record sits in the audit tier, not in `docs/decisions/` — see §4 |

### 5.8 PO-14 — `NOT FOUND`

| Required field | Result |
|---|---|
| PO ID | `PO-14` — **not present anywhere in the project** |
| Original decision title | `NOT FOUND` |
| Original question / requirement | `NOT FOUND` |
| Options considered | `NOT FOUND` |
| Recorded PO selection | `NOT FOUND` |
| Conditions or notes | `NOT FOUND` |
| Decision date / context | `NOT FOUND` |
| Source evidence | No source. Exact strings searched, none matching: `PO-14`, `PO 14`, `PO#14`, `PO-14` zero-padded as `PO-014`, and the separated forms matched by `PO[^\w]{0,3}0?14([^0-9]|$)` |
| Confidence | **`NOT FOUND`** |

Searches covering this exact ID: §2.2 rows 2, 3, 4, 5, 6, 7, 8 and 9. All returned zero. The ID falls immediately after the highest allocated ID (`PO-13`), which is the first place a "missing decision" would be expected — and it is genuinely absent, including from deleted history.

### 5.9 PO-15 — `NOT FOUND`

| Required field | Result |
|---|---|
| PO ID | `PO-15` — **not present anywhere in the project** |
| Original decision title, question, options, recorded selection, conditions, date | `NOT FOUND` (all six fields) |
| Source evidence | No source. Strings searched: `PO-15`, `PO 15`, `PO#15`, `PO-015`, and `PO[^\w]{0,3}0?15([^0-9]|$)` |
| Confidence | **`NOT FOUND`** |

Searches covering this exact ID: §2.2 rows 2, 3, 4, 5, 6, 7, 8 and 9. All returned zero.

### 5.10 PO-16 — `NOT FOUND`

| Required field | Result |
|---|---|
| PO ID | `PO-16` — **not present anywhere in the project** |
| Original decision title, question, options, recorded selection, conditions, date | `NOT FOUND` (all six fields) |
| Source evidence | No source. Strings searched: `PO-16`, `PO 16`, `PO#16`, `PO-016`, and `PO[^\w]{0,3}0?16([^0-9]|$)` |
| Confidence | **`NOT FOUND`** |

Searches covering this exact ID: §2.2 rows 2, 3, 4, 5, 6, 7, 8 and 9. All returned zero.

### 5.11 PO-17 — `NOT FOUND`

| Required field | Result |
|---|---|
| PO ID | `PO-17` — **not present anywhere in the project** |
| Original decision title, question, options, recorded selection, conditions, date | `NOT FOUND` (all six fields) |
| Source evidence | No source. Strings searched: `PO-17`, `PO 17`, `PO#17`, `PO-017`, and `PO[^\w]{0,3}0?17([^0-9]|$)` |
| Confidence | **`NOT FOUND`** |

Searches covering this exact ID: §2.2 rows 2, 3, 4, 5, 6, 7, 8 and 9. All returned zero. **A requested range `PO-14 … PO-17` does not exist as a range anywhere**: the range's own boundaries would have appeared in a table or a sentence, and no such sentence exists (row 3's range regex searched for exactly this).

### 5.12 PO-21 — `NOT FOUND`

| Required field | Result |
|---|---|
| PO ID | `PO-21` — **not present anywhere in the project** |
| Original decision title, question, options, recorded selection, conditions, date | `NOT FOUND` (all six fields) |
| Source evidence | No source. Strings searched: `PO-21`, `PO 21`, `PO#21`, `PO-021`, and `PO[^\w]{0,3}0?21([^0-9]|$)` |
| Confidence | **`NOT FOUND`** |

**Important disambiguation.** The tree contains a very large number of **`MP-21`** references (task MP-21, the subscription-lifecycle task, deferred under **PO-07**) and **`MP-23`**, **`MP-04`**, **`MP-26`** references. `MP-nn` is the *task* namespace, `PO-nn` the *decision* namespace. No string in either repository reads `PO-21`, `PO-23` or `PO-25`. A `PO-2x` decision ID would also have to sit outside the series' own stated range (PO-01…PO-13), and the audit's own sentence fixes that range.

### 5.13 PO-23 — `NOT FOUND`

| Required field | Result |
|---|---|
| PO ID | `PO-23` — **not present anywhere in the project** |
| Original decision title, question, options, recorded selection, conditions, date | `NOT FOUND` (all six fields) |
| Source evidence | No source. Strings searched: `PO-23`, `PO 23`, `PO#23`, `PO-023`, and `PO[^\w]{0,3}0?23([^0-9]|$)` |
| Confidence | **`NOT FOUND`** |

The only `23` of consequence in this area is **task MP-23** (BR §43 operational reporting), decided on 26 November 2026 as **Option A** — recorded in `docs/decisions/AMSDP_Owner_Decisions_26_November_2026_V1.0.md:18` as *"**MP-23** — **Option A — implement the complete approved Business Rules §43 reporting scope**"*. That is an `MP-` decision, **not** PO-23, and it is not reported here as PO-23.

### 5.14 PO-25 — `NOT FOUND`

| Required field | Result |
|---|---|
| PO ID | `PO-25` — **not present anywhere in the project** |
| Original decision title, question, options, recorded selection, conditions, date | `NOT FOUND` (all six fields) |
| Source evidence | No source. Strings searched: `PO-25`, `PO 25`, `PO#25`, `PO-025`, and `PO[^\w]{0,3}0?25([^0-9]|$)` |
| Confidence | **`NOT FOUND`** |

The nearest real identifier is **task MP-25** (display and tracking rate limiting, referenced at `docs/audit/AMSDP_Requirements_Reconciliation_and_Implementation_Gap_Audit_V1.0.md:847` as *"GAP-20 / MP-25"*). Again an `MP-` identifier, not a decision ID, and not reported as PO-25.

---

## 6. Conflict and version chronology

| Date | Event | Source (path · commit) | Effect on the requested IDs |
|---|---|---|---|
| 2026-11-06 | UI/UX assessment publishes a `D-01 … D-12` "product-owner decision register" | `docs/AMSDP_UI_UX_Blueprint_Structured_Assessment_V1.0.md` §15 · `eb87cac` | **None.** Different namespace; no `PO-nn` ID |
| 2026-11-13 | Q-1 … Q-6 decided | `docs/decisions/AMSDP_Owner_Decisions_Q1_Q6_V1.0.md` · `ff92558` | **None.** Different namespace |
| 2026-11-24 | **PO-13 APPROVED** (multi-display DQDS); PO-02 resolved; MP-06 as compliance; `docs/plan/` ratified | `docs/audit/…Gap_Audit_V1.0.md` §15 A-2 (line 770–781) · Docs Index 1721–1730 · MP-46 request line 66 · commit `232d103` | **Restores PO-13.** Establishes the highest ID |
| 2026-11-25 | Decision pack issued — **a request, not a record** | `docs/implementation/AMSDP_Product_Owner_Decision_Pack_V1.0.md` · `c0fc448` | Supplies the verbatim question, options and response-sheet lines |
| 2026-11-25 | **PO-01, PO-03 … PO-12 approved** as the recommended options; B-4 left unresolved ("other") | `docs/decisions/AMSDP_Owner_Decisions_25_November_2026_V1.0.md` · `6fa7e6f` | **Restores PO-04, PO-05, PO-06, PO-10, PO-11, PO-12** |
| 2026-11-25 (later) | Addendum A-1 — Q-1 and Q-2 approved, repository push authorised, demo-data limits set | 25 Nov record §11 (lines 305–377), same file | Append-only; **no `PO-nn` change** |
| 2026-11-26 | MP-23 Option A; **MP-04 Option B**; **PO-05 superseded for MP-04 only**, MP-26 stays deferred | `docs/decisions/AMSDP_Owner_Decisions_26_November_2026_V1.0.md` · `62b2fac` | **PO-05 becomes CONFLICTED-in-part** — the only conflict in this recovery |
| 2026-12-02 / 03 | `P-DRS-1` … `P-DRS-3` decided | `docs/decisions/AMSDP_Owner_Decisions_2_December_2026_V1.0.md` · `7835150` | **None.** Different namespace; silent on `PO-nn` |
| 2026-12-10 | Register and Docs Index head (Windows) | `4e1efe1` | Derivative restatement only. Register line 379 already records the PO-05 supersession |
| 2026-12-09 | **This retrieval task** — read-only | — | No decision activity, no change |

**The conflict, stated exactly.** Both versions are preserved above and neither is declared the winner:

> **25 Nov 2026** — *"PO-05: Approve Option C — defer MP-04 and MP-26; re-open W3 on the stated trigger"* (`…25_November_2026_V1.0.md:77`)
>
> **26 Nov 2026** — *"**PO-05** — **SUPERSEDED for MP-04** — The 25 November deferral (PO-05: Approve Option C — defer MP-04 and MP-26) no longer applies to MP-04. **MP-26 remains deferred** — this record does not re-open it"* (`…26_November_2026_V1.0.md:20`)

**Provenance and chronology.** The 26 Nov file states its own supersession scope in its header (*"Supersedes, for the items named below only: PO-05 in … §2.4"*, lines 5–7) and the register records the same (line 379). That is a documented, dated, self-limiting supersession — not an unexplained divergence. A reader may therefore rely on it, but this report does not itself ratify it: the Product Owner should confirm that "MP-26 remains deferred" is still the current intent, because it is the one clause that carries forward.

**No other conflict exists** among the recovered IDs. Where two wordings of the *same* decision appear, they are the pack's card block and its response-sheet row — both written by the agent in the request, and the record quotes the sheet. That is a derivation detail, not a conflict, and it is noted per ID in §5.4 (PO-10) and §5.2 (PO-05).

---

## 7. Missing items and exactly where the search was performed

| ID | What is missing | Where it was searched | What would close it |
|---|---|---|---|
| **PO-14** | Entire decision | §2.2 rows 2–9: working tree (tracked + untracked), 702 commits by pickaxe, 134 ref trees, 126 unreachable commits, Cline task store, Ubuntu host of record | A source outside both repositories (§2.3), or an explicit PO statement that the ID was never allocated |
| **PO-15** | Entire decision | Same | Same |
| **PO-16** | Entire decision | Same | Same |
| **PO-17** | Entire decision | Same | Same |
| **PO-21** | Entire decision | Same, plus disambiguation from `MP-21` (§5.12) | Same |
| **PO-23** | Entire decision | Same, plus disambiguation from `MP-23` (§5.13) | Same |
| **PO-25** | Entire decision | Same, plus disambiguation from `MP-25` (§5.14) | Same |

**No gap was filled with an assumption.** Nothing in §5.8–§5.14 proposes a plausible title, question, option set, outcome or date for any missing ID, and nothing in this report treats a later recommendation, a work-package status or the consolidated baseline summary as a substitute for the original decision evidence.

---

## 8. Conclusion

### `PARTIALLY RESTORED`

| Outcome | IDs | Basis |
|---|---|---|
| **`VERIFIED`** — restored with original wording, options, disposition, conditions and dated provenance | **PO-04, PO-05 (in part), PO-06, PO-10, PO-11, PO-12, PO-13** | Each has a decision record that quotes the answered response line and states the effect; each is corroborated by at least one independent artefact (the work-package register, the Docs Index annex, or the MP-46 decision request) |
| **`CONFLICTED` in part** | **PO-05** | 25 Nov deferral vs 26 Nov supersession for MP-04 only. Both preserved in §5.2 and §6; **not arbitrated here** |
| **`NOT FOUND`** — no trace in the project, its history, its tooling state or its host of record | **PO-14, PO-15, PO-16, PO-17, PO-21, PO-23, PO-25** | §2.2 rows 2–9 returned zero for every exact and variant form; §7 records exactly where each search was run |

**What this means for final PO baseline ratification.** The baseline that can be ratified from evidence today is **PO-01 … PO-13**. Of those, **PO-01 and PO-03 … PO-12** have a decision record in `docs/decisions/`; **PO-02** (resolved 2026-11-24) and **PO-13** (approved 2026-11-24) have their records inside the audit's Amendment A-2 (§4, and Docs Index lines 1727–1728). The IDs PO-14…PO-17, PO-21, PO-23 and PO-25 **cannot be ratified from this repository**, because there is nothing here to ratify: no title, no question, no options, no outcome, no date. Ratifying them would require the Product Owner to supply the decision text, which is a **PO act of original decision**, not an act of recovery.

**Three possible next steps — for the Product Owner to choose; none has been taken:**

1. Supply the external register/transcript in which PO-14…PO-17, PO-21, PO-23 and PO-25 were recorded, so a further read-only pass can verify and quote it.
2. Declare that those IDs were **never allocated in this project**, which closes the recovery as "no such decisions exist" rather than "decisions lost".
3. Allocate the IDs now as **new** decisions, recorded in `docs/decisions/` in the project's own format — explicitly a new decision, not a restoration.

---

## 9. Confirmation that no implementation or data changes were made

Every prohibition in the task's §7 was observed. Specifically:

| Prohibition | Status |
|---|---|
| Modify application code, tests, configuration, SQL or migrations | **Not done** — no file under `backend/`, `frontend/`, `scripts/`, `_tools/` or `.github/` was opened for writing |
| Modify or query any database | **Not done** — no `psql`, no SQL, no migration, no `alembic`, no connection attempt of any kind, on Windows or on the host |
| Access production systems or production patient data | **Not done** — no such system was contacted; the only network access was read-only `git`/`grep`/`ls` over the existing SSH path to the development host |
| Deploy, publish, push, merge, commit or rewrite Git history | **Not done** — `git` was used only for read-only queries (`status`, `log`, `grep`, `rev-parse`, `for-each-ref`, `fsck --unreachable`). Nothing was staged, committed, pushed, fetched, rebased, reset, cleaned or stashed. `HEAD` is unchanged at `4e1efe16bdb1df350d9a4b34d9f8ab0ac487727a` |
| Delete, rename, overwrite or move existing files | **Not done** — the report path did not exist (`Test-Path` returned `False` before writing), so nothing was overwritten |
| Alter the existing PO register, or mark missing decisions approved | **Not done** — no file in `docs/decisions/`, `docs/plan/` or `docs/governance/` was modified. Nothing in this report marks any ID approved, and the missing IDs are recorded as `NOT FOUND` |
| Create a new competing PO register | **Not done** — no register was created. §3 and §4 identify `docs/decisions/` as the canonical location and this document points at it rather than replacing it |
| Infer historical wording from the brief or later recommendations | **Not done** — every quotation in §5 is copied from a cited file and line; the missing IDs carry no proposed wording at all |

**Files created:** exactly one — `docs/po-recovery/AMSDP-PO-RESTORE-01-REPORT.md` (this document).
**Files changed:** none. **Directories created:** `docs/po-recovery/` (required by the task's specified path).

**Disclosed residue:** three scratch files were written to the operating system's temporary directory (`%TEMP%`) to capture long scan results, **outside** the repository, and were deleted in the same session. No scratch file was created inside `E:\amsdp`.

---

## 10. Governance, placement and compliance notes

### 10.1 Governance documents applied

| Rule | How it was applied here |
|---|---|
| `.clinerules` §2 (routing) | Task parsed as the *Documentation: reading project docs, writing reports* domain; the domain's listed documents were used. No skill slot was available (see §10.3) |
| `.clinerules` §3 (non-negotiables) | No secret was printed, copied or inferred. `docs/demo/AMSDP_Demo_Credentials_V1.0.md` was **not** opened. No credential, token, DSN or password appears in this report. The credential-adjacent statements quoted from PO-10 are about *exposure*, and contain no secret |
| `.clinerules` §7 (evidence standard) | Every claim is tied to a file and line, a command and its output, or a commit. `NOT FOUND` is stated as a finding, never softened into "likely". No test suite was run, so **no `TESTED` claim is made** |
| `.clinerules` §11 (placement) | See §10.2 — one recorded deviation |
| `.clinerules` §12 (reading policy) | Sources were located by pattern and content search, then read at the cited line ranges. The Docs Index was read (lines 1721–1745) and searched, and it is the source of the provenance statement quoted in §3 and §4. Reading order followed the **task's** search-first instruction, which is the higher-precedence instruction for this task |
| `.clinerules` §13 (environment) | The host of record was reached only through the established SSH path, with read-only commands; the `:5433`-on-Windows trap described in §13.2 was avoided by not testing any Windows-local database address |
| `.clinerules` §14 (git authority) | Deliberately **not** exercised. No commit, no push — the task forbids both |

### 10.2 Placement deviation — recorded, not hidden

`.clinerules` §11 requires every agent-created document to sit under `docs/` in **an existing subject subfolder** and forbids creating near-duplicate folders. This report was written to `docs/po-recovery/`, a **new folder**, because the task specified that exact path.

- **Resolution applied:** §1 precedence puts an explicit project-owner instruction (level 2) above project governance (level 3). The task's path was therefore followed, and the divergence is recorded here rather than absorbed silently.
- **The two §11-compliant alternatives**, if the owner prefers one: `docs/decisions/` (the subject is decision retrieval) or `docs/audit/` (the subject is a read-only evidence exercise). Moving this file later is a **migration** under §11 — destination collision check, byte-for-byte preservation with SHA-256 before/after, and a manifest entry under `docs/governance/`. **Nothing was moved**, and no manifest entry was created.
- **Filename:** the specified name `AMSDP-PO-RESTORE-01-REPORT.md` does not follow the `AMSDP_<Topic>_<Version>.md` convention of §11. It was used verbatim because the task specified it. If the PO wants convention compliance, a rename is a migration and must be recorded.

### 10.3 Skills

No skill package is installed in this workspace — verified in this session: `Test-Path` returned **False** for `.clinerules/skills`, `.claude/skills` and `skills`. Per `.clinerules` §4 and §6, the governance documents in §10.1 were used instead, and that fact is stated rather than a skill being claimed.

### 10.4 Outstanding obligation created by this document

`.clinerules` §12 requires that creating a document obligates an index update in the same task. **That obligation is deliberately not discharged here**, because this task forbids modifying existing files, and `docs/governance/AMSDP_Docs_Index_V1.0.md` is an existing file. It is therefore left **open and recorded**: a separately authorised task must either register this report in the Docs Index (new entry, next revision per the §D-5 rule: highest recorded revision + 1) or remove the document.

### 10.5 What this report does not claim

1. It is **not** a ratification of the PO baseline, and it ratifies nothing.
2. It is **not** an acceptance of any deliverable; nothing here is `ACCEPTED`.
3. It is **not** proof that the missing decisions do not exist — only that they are absent from everything reachable from this workspace and its host of record (§2.3).
4. It does **not** recommend that any missing ID be created, inferred or filled (§7).
5. It did **not** run a test suite, a build, a container, a migration, a query or a deployment; the only verification performed is the reading, the searches and the Git queries recorded in §2.2 and §9.

