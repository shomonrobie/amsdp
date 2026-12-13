# AMSDP — Architecture V1.2: PO Decision and Review Reconciliation Matrix

**Document ID:** `AMSDP_Architecture_V1.2_PO_Decision_and_Review_Reconciliation_Matrix`
**Version:** 1.0
**Date:** 2026-12-10
**Author:** Cline (agent), on the Windows development workstation
**Subject:** `..._Architecture_V1.2.md` — what it reflects, what it does not, and what remains
**Status:** **`AUTHORED — RECONCILIATION EVIDENCE ONLY`**
**Authority:** none. This matrix records coverage; it approves nothing.

---

## 1. Method

Three independent axes are reconciled, because they answer three different questions and merging them hides defects:

| Axis | Question | Rows |
|---|---|---|
| **Decision axis** | Does the architecture reflect every PO decision that governs it? | `POB-01`…`POB-26`; `D-1`…`D-8`; the eight `D-x.y` |
| **Defect axis** | Is every verified review finding dispositioned — corrected, resolved, deferred or explicitly out of scope? | `JR-01`…`JR-25`; `V-01`…`V-15` |
| **Question axis** | Is every question the review referred to the PO either answered by the baseline or left visibly open? | `PD-1`…`PD-9` |

**Verdict vocabulary.** `FULLY REFLECTED` — implemented with no gap found. `REFLECTED — PROVIDER/ENVIRONMENT GAP` —
design and gates complete, but execution depends on an act only the owner can authorise. `REFLECTED — SCOPE NOTE` —
implemented, with a boundary or residual limitation stated. `DEFERRED` / `OUT OF SCOPE` — deliberately not
implemented here, with the reason. `OPEN — NOT ANSWERED` — a genuine question still unanswered, registered in V1.2
§W.6.

**Discipline.** A finding is dispositioned at the **verified** value, not at its original wording. Where the
verification says *withdrawn*, *partially correct* or *already correct*, that is what the row says. Where a finding's
premise about the code is wrong, it is recorded as such rather than silently "passed" (`JR-10`).

## Part 1 — The 26 approved baseline decisions

| ID | Decision (condensed, not paraphrased away) | V1.2 sections | Verdict | Remaining gap |
|---|---|---|---|---|
| `POB-01` | Four organisation types: Hospital, Clinic, Diagnostic Center, Independent Doctor/Chamber | §G.1 | **FULLY REFLECTED** | Stored `facility_type` vocabulary unread (`Q-E`); the design does not depend on it |
| `POB-02` | Organisation → branch/facility → floor → room; floors and rooms optional; chambers not forced | §G.1, §C.7, §F.4 | **FULLY REFLECTED** | None. The tables already exist (`RV-01`); only policy is new |
| `POB-03` | Organisation Admin is organisation-wide, with no implicit platform or unrestrained clinical access | §F.2, §F.4, §L.1 | **FULLY REFLECTED** | None |
| `POB-04` | Branch/Facility Admin limited to the assigned branch | §F.2, §F.4, §G.7 | **FULLY REFLECTED** | None |
| `POB-05` | Receptionist optional, created by an authorised admin, branch-scoped, reassignable, history retained | §F.2, §F.4, `G-I8`, §G.7, §L.1 | **FULLY REFLECTED** | Branch requirement is a write-path validation, not a column constraint (`Q-F` records the stronger option) |
| `POB-06` | Floor Assistant: branch + floor; manages permitted queues/appointments for that floor's doctors | §F.2, §F.3, §F.4, §G.7, T-21 | **FULLY REFLECTED** | Exact capability basket is design detail; the **scope** is the ruling and is fixed |
| `POB-07` | Doctor Assistant: assigned doctor + branch + floor | §F.2, §F.3, §F.4, §G.7 | **FULLY REFLECTED** | None |
| `POB-08` | Distinct assistant roles; operational access ≠ clinical access | §F.3 (clinical row), `F-I5`, §G.7, §V | **FULLY REFLECTED** | None — enforced by namespace separation; tested in `WPA-14`/`WPA-11` |
| `POB-09` | One active operational role per person per organisation | `G-I1`, `F-I6`, §J.6 | **FULLY REFLECTED** | Overlap prevention is lock + check until `Q-F`'s constraint is decided |
| `POB-10` | Effective-dated changes; old ends and new begins at the instant; no early activation | §G.5, `F-I9`, `M-10`, T-22 | **FULLY REFLECTED** | Same as `POB-09`: the database constraint is a recorded hardening step, not a claim |
| `POB-11` | Multiple staff may share the same role | `G-I10` | **FULLY REFLECTED** | None — no uniqueness on role+scope, by design |
| `POB-12` | Assignments are explicit records; history retained; never overwrite | §G.5, §G.2 | **FULLY REFLECTED** | None |
| `POB-13` | Per-organisation patient accounts/self-service switch; discovery and booking when on; disable ≠ erase; no duplicate identity on re-enable; distinct principal | §I.7.1–§I.7.3, §F.1, §R | **REFLECTED — PROVIDER GAP** | Activation and end-to-end verification need a channel (`Q-A`/`B-2`) |
| `POB-14` | Patient accounts grant no clinical access | §F.3.1, §I.7.3, `TP-6`, T-24 | **FULLY REFLECTED** | None — disjoint namespace; no clinical route exists in the patient router |
| `POB-15` | Provider-independent adapter; mobile OTP preferred, email MVP alternative; verified contact before patient self-service; staff-assisted flows never blocked; provider selection open | §I.3, §I.5, §I.7.1, §J.5 | **REFLECTED — PROVIDER GAP** | Provider not selected, by the ruling's own instruction (`Q-A`) |
| `POB-16` | Multi-organisation work; separate memberships; no permission carry-over; tenant-scoped reads and writes | §G.4, §G.8, `F-I7`, §G.10 | **FULLY REFLECTED** | None; the grant-filter fix is a one-line change in `WPA-4` |
| `POB-17` | Idempotency: same key + same payload replays; different payload `409`; new key new operation; effects occur once | §J.2 (step 1.5), §J.3, `M-14`, T-23 | **FULLY REFLECTED** | None in design; proving it needs a database (`B-1`) |
| `POB-18` | Scoped roles — a role name grants neither organisation-wide nor platform authority | §F.4, §F.2 rule 3, `F-I4` | **FULLY REFLECTED** | None |
| `POB-19` | Platform administration separated from tenant administration | §F.1, §F.6, §K.1, §L.2, `D-1`, `D-3` | **FULLY REFLECTED** | Implementation needs `M-5` (`WPA-6`) |
| `POB-20` | `ROLE_AMSDP_ADMIN`, `amsdp_admin`, `AMSDP Admin`; separate platform and tenant namespaces | §F.2, §H.6, §K.5, §I.6 | **FULLY REFLECTED** | The role's **rank** against `org_admin` is not fixed by this decision (`Q-D`) |
| `POB-21` | `branch_admin` is not a managed-organisation role; rule applies to `org_admin` and `amsdp_admin` | §G.6 | **FULLY REFLECTED** | None |
| `POB-22` | Tenant `staff_users.username` globally unique for this programme | §I.6, §H.6 | **FULLY REFLECTED** | None |
| `POB-23` | Mobile optional for staff; email verification available | §I.2, §I.6 | **FULLY REFLECTED** | None |
| `POB-24` | Re-login after session expiry in MVP; freshness, per-session revocation and invalidation preserved | §H.5 | **FULLY REFLECTED** | None — no refresh token introduced |
| `POB-25` | Remove legacy aliases only after ≥ one full maximum token lifetime **and** evidence | §H.6, §K.5 | **REFLECTED — SCOPE NOTE** | `R-3` may legitimately never run; evidence collection is `WPA-6`'s acceptance criterion |
| `POB-26` | BMDC verification for doctors; no general additional staff proofing in MVP | §G.8, §I.8 | **REFLECTED — SCOPE NOTE** | Whether BMDC is a gate or a record is unstated by the decision (`Q-G`); the conservative reading is implemented |

**Count: 26 decisions — 22 `FULLY REFLECTED`, 2 `REFLECTED — PROVIDER GAP`, 2 `REFLECTED — SCOPE NOTE`; 0 missing,
0 weakened, 0 expanded.**

---

## Part 2 — The eight architecture rulings and the eight sub-decisions

### 2.1 `D-1`…`D-8` (technical rulings of 2026-12-09, still in force)

| ID | Ruling | V1.2 sections | Verdict | Note |
|---|---|---|---|---|
| `D-1` | remove `org.create` from `org_admin`; `POST /api/v1/orgs` platform-only | §F.3, §J.1 | **FULLY REFLECTED** | Reinforced by `POB-19` |
| `D-2` | refuse platform clinical creation; support only via an authorised mechanism | §K.1, §K.4, `F-I3` | **FULLY REFLECTED** | Supported by `POB-03` |
| `D-3` | separate platform identity plane | §F.1, §G.9, `M-5` | **FULLY REFLECTED** | Named per `POB-19`/`POB-20` |
| `D-4` | `staff_users.organization_id` nullable, **last** | §G.3, `M-6`, §N.3 | **FULLY REFLECTED** | `M-6` placed once (`JR-19`) |
| `D-5` | verified email/mobile as login identifiers; username compatible | §I.6, `M-3b` | **FULLY REFLECTED** | Narrowed consistently with `POB-22`/`POB-23` |
| `D-6` | `ver` + `jti` | §H.5, `M-3a`, `M-8` | **FULLY REFLECTED** | Refresh posture set by `POB-24` |
| `D-7` | rename in three reversible stages | §K.5, `M-9a` | **FULLY REFLECTED** | Gate strengthened by `POB-25` |
| `D-8` | one managed organisation; many work memberships; database-enforced | §G.6, `M-9` | **FULLY REFLECTED** | Narrowed by `POB-21` (branch_admin excluded) |

**The baseline's caveat about these rulings is preserved in intent** (V1.2 §W.2): they are rulings on **decisions**,
and they never constituted approval of Architecture V1.1 — nor do they approve V1.2.

### 2.2 The eight sub-decisions, and their resolution

| ID | Question | V1.1 status | Status in V1.2 | Resolved by | Gap |
|---|---|---|---|---|---|
| `D-8.1` | Is `branch_admin` a managed-organisation role? | open, with a recommendation | **RESOLVED — no** | `POB-21` | none |
| `D-8.2` | Which identity artefact upgrades proofing? | open, with a recommendation | **RESOLVED — BMDC for doctors; nothing general** | `POB-26` | gate-vs-record is `Q-G` |
| `D-5.1` | Username global or per organisation? | open, with a recommendation | **RESOLVED — global** | `POB-22` | none |
| `D-5.2` | Mobile required or optional? | open, with a recommendation | **RESOLVED — optional; email is the MVP channel** | `POB-23`, `POB-15` | none |
| `D-6.1` | Refresh tokens or re-login? | open, with a recommendation | **RESOLVED — re-login on expiry** | `POB-24` | none |
| `D-7.1` | Exact constant, token and label | open, with a proposal | **RESOLVED — `ROLE_AMSDP_ADMIN` / `amsdp_admin` / `AMSDP Admin`** | `POB-20` | none |
| `D-7.2` | When is `R-3` scheduled? | open, with a recommendation | **RESOLVED — after one full token lifetime *and* evidence** | `POB-25` | none |
| `I-2` | Separate platform username namespace? | open, with a recommendation | **RESOLVED — yes, separate table and uniqueness** | `POB-20` | none |

**One correction inside this table.** V1.1 used `D-7.2` for two questions — the alias-removal timing and a
post-rename *capability set*. The baseline's `D-7.2` is the timing, so the capability question is **not** resolved
and is registered as `Q-D` (V1.2 §W.6). It is **not** counted as resolved above.

---

## Part 3 — The 25 joint-review findings, at their verified value

The verification's verdict is reproduced first, then the disposition in V1.2. *Corrected* means the architecture was
changed; *out of scope* means the finding concerns a different document and is named, never silently dropped.

| JR | Verified verdict | Disposition in V1.2 |
|---|---|---|
| `JR-01` | **CONFIRMED CORRECT** — §S called the rename deferred while §W.1 recorded `D-7` `APPROVED` | **CORRECTED.** §S lists the rename as **in scope** with its package and gates; `POB-20`/`POB-25` also settle it |
| `JR-02` | **CONFIRMED CORRECT** — voice-pack "untouched" contradicted the 26 Nov re-opening | **CORRECTED.** §S states MP-04 re-opened for MP-04 only and reported (not accepted), MP-26 deferred, MP-47 separate |
| `JR-03` | **PARTIALLY CORRECT** — replay branch unreachable and unimplementable; anchor (iii) wrong (`V-09`); policy half unregistered (`V-03`) | **CORRECTED.** `M-14` provides the store; step 1.5 precedes the policy check; §J.3 defines replay vs `409` per `POB-17`; §G.6 states the index is on `staff_user_id`. The policy question is answered **by the baseline**, not by the architecture |
| `JR-04` | **CONFIRMED CORRECT** — `M-3` owned by `WPA-7` while `WPA-5` claimed it and ran first | **CORRECTED.** `M-3` split into `M-3a` (`WPA-5`) and `M-3b` (`WPA-7`) |
| `JR-05` | **CONFIRMED CORRECT (finding); withdrawn at its §11 restatement** (`V-11`) | **RESOLVED AS WITHDRAWN** — no contradiction exists, because `B-8` scoped the gate to *acceptance*. V1.2 keeps the narrow point: §U.2 separates "authorisation to implement" from "eligibility for acceptance" |
| `JR-06` | **CONFIRMED CORRECT** — the roadmap's git/deploy prohibitions predate `.clinerules` §14/§15 | **OUT OF SCOPE (roadmap).** Recorded here so it is not lost; V1.2 §Y.2 defers to §14/§15 |
| `JR-07` | **CONFIRMED CORRECT** — absolute migration prohibition vs conditional policy | **OUT OF SCOPE (roadmap).** The architecture's migration plan is unchanged in substance; §N.5 lists every data act and its approval |
| `JR-08` | **CONFIRMED CORRECT** — the specified transaction could not record its own refusal | **CORRECTED.** §J.4 splits effect audit (inside) from denial audit (own transaction); `WPA-8` gains a test |
| `JR-09` | **CONFIRMED CORRECT** — two predicates, neither labelled by moment | **CORRECTED.** §G.6 labels both and names the steady state; `POB-21` settles `D-8.1` |
| `JR-10` | **CONFIRMED CORRECT as to the documents** — no floor level in the architecture or the business rules | **CORRECTED — with a factual correction of the finding.** §G.1/§C.7 model the hierarchy; **but `RV-01` shows the code already had floor/department/room tables and 17 facility routes**, so the "no floor entity" premise is wrong about the repository. Its *action* was right |
| `JR-11` | **CONFIRMED CORRECT** — one `assistant` role where the PO model has two | **CORRECTED.** §F.2/§F.3/§G.7 split the roles with distinct scopes; `POB-06`…`POB-08` settle it |
| `JR-12` | **CONFIRMED CORRECT** — no effective dating, no pending state, no history query | **CORRECTED.** §G.5 designs ranges, the scheduling transaction, guarded activation and past-date queries; `POB-10`/`POB-12` require it |
| `JR-13` | **CONFIRMED CORRECT** — branch optional in the schema, mandatory in the PO model | **CORRECTED.** `G-I8` requires a branch for receptionist/branch-admin; an organisation with no receptionist is explicitly valid (`POB-05`) |

| `JR-14` | **CONFIRMED CORRECT** — four types as one column with no derived behaviour | **CORRECTED.** §G.1 derives per-type checklist, terminology and multi-branch policy, and states that the type never narrows API acceptance |
| `JR-15` | **CONFIRMED CORRECT** — patient in the PO role list, "not a principal" in an approved IAM spec | **CORRECTED.** §I.7 designs the patient principal; §I.7.4 reconciles IAM §3.1 by scope and proposes a revision note; `POB-13` forbids cancelling the direction |
| `JR-16` | **CONFIRMED CORRECT** — the operational/clinical boundary was structural but untested | **CORRECTED.** `F-I5`, a matrix clinical row in §F.3, and a negative test in `WPA-14`/`WPA-11` |
| `JR-17` | **CONFIRMED CORRECT** — the roadmap's PO-recovery account is out of date | **OUT OF SCOPE (roadmap).** Neither document under review is this architecture; recorded for completeness |
| `JR-18` | **CONFIRMED CORRECT** — MP-26's deferral and MP-47's separation unrecorded | **CORRECTED.** §S states both and distinguishes them from MP-04 |
| `JR-19` | **PARTIALLY CORRECT** — `M-6` in four readings; §N.2/§N.3 agree, §U.2 conflicts, §W.1 places it nowhere (`V-08`) | **CORRECTED.** `M-6` has one placement, stated identically in §N.2, §N.3, §U.2 and §W.2 |
| `JR-20` | **CONFIRMED CORRECT** — package count/sequence described inconsistently across documents | **CORRECTED in the architecture** (§U.1/§U.2 state 16 packages and the order). The roadmap's own count is out of scope |
| `JR-21` | **CONFIRMED CORRECT** — stale blocker claims about test DB and deployment authority | **CORRECTED.** §Q.1 and §W.4 state `B-1` as the only test blocker; §Y.2 defers deployment to §15 |
| `JR-22` | **CONFIRMED CORRECT** — the roadmap lacks a governance/skills-compliance section | **OUT OF SCOPE (roadmap).** V1.2 §Z carries this document's own |
| `JR-23` | **CONFIRMED CORRECT** — roadmap lifecycle labels are orthogonal to `.clinerules` §7 evidence states | **OUT OF SCOPE (roadmap).** V1.2 uses only the §7 vocabulary (§A.5) |
| `JR-24` | **PARTIALLY CORRECT** — the finding stands and is stronger; the "fifth file" arithmetic was wrong (`V-04`) | **OUT OF SCOPE (documentation placement).** Recorded as `Q-B` / `PD-7` in §W.6, routed to a separate Docs Index task |
| `JR-25` | **CONFIRMED CORRECT, and understated** — three `D-n` collision sets, not two (`V-14`) | **CORRECTED as provenance.** §W.2 and §D record the identifier-collision warnings and never infer architecture approval from a ruling |

**Tally: 18 findings dispositioned by correcting the architecture (5 of them — `JR-03`, `JR-19`, `JR-20`, `JR-21`,
`JR-24` — only in the part that targets the architecture); 6 recorded as `OUT OF SCOPE` with a stated reason (5
roadmap, 1 documentation placement); 1 `RESOLVED AS WITHDRAWN` (`JR-05`). Total 25, none unaccounted for.**

**Two rows a reviewer should read twice.** `JR-10` is the only finding whose *premise* the architecture corrects
(`RV-01`): the code had the hierarchy, the documents did not. `JR-24` is the only one that is genuinely outside this
document's authority: it asks where a planning document lives, which is a documentation-governance question and is
carried as open matter `Q-B`.

---

## Part 4 — The 15 verified corrections (`V-01`…`V-15`), and what happened to each

These corrections target the **joint review report**, not the architecture. Their disposition here is therefore
"applied to the architecture where applicable" or "not applicable — a defect in the review document", stated with
the reason. None of them was used to justify a change to a PO decision.

| V | What the verification found | Disposition in V1.2 |
|---|---|---|
| `V-01` | §12.7 of the review asserted a PO approval of Architecture V1.1 that does not exist | **APPLIED IN PRINCIPLE.** V1.2 claims no approval anywhere, states V1.1 was never approved (§A.1), and repeats its own status three times (§ header, §Z.5, closing). The review document itself was not edited |
| `V-02` | §11 R5's justification — "a document the PO has already approved in principle" — is false | **APPLIED IN PRINCIPLE.** No section of V1.2 treats V1.1 as approved, and no change is justified by a non-existent approval |
| `V-03` | JR-03's policy question was never registered (`PD-9` missing) | **RESOLVED — BY THE BASELINE, NOT BY THIS DOCUMENT.** `POB-17` answers the substance (replay, not refusal). V1.2 §J.3/§J.4 record that the ninth question is answered, and §W.6 does not reopen it. Registering `PD-9` in the review remains the review's own repair |
| `V-04` | The review's "fifth file" arithmetic is wrong; seven `.md` files exist | **NOT APPLICABLE (review document).** Recorded; the placement question is `Q-B`/`PD-7` and outside this architecture |
| `V-05` | The review's claim that 168 routes "still hold" is wrong; the tree holds 172 | **APPLIED.** §C.1, §M.1, §U.2, §V and §Z.3 now state **172** with the measurement method and the +4 localisation |
| `V-06` | A mis-citation from §12.3 to §12.2 inside the review | **NOT APPLICABLE (review document).** Noted; no architecture change implied |
| `V-07` | "the three places where graph and prose disagree" is imprecise | **NOT APPLICABLE (review document).** No architecture change implied |
| `V-08` | JR-19's "three of four readings" understates; §W.1 places `M-6` nowhere | **APPLIED.** §N.2/§N.3/§U.2/§W.2 give `M-6` one placement, and §N.2 says so explicitly |
| `V-09` | JR-03(iii)'s anchor is wrong: the index is on `staff_user_id`, not on a verified identifier | **APPLIED.** §G.6 states the index and its column, and separates it from the verified-identifier uniqueness on `staff_users` |
| `V-10` | The word "shipped" invites a delivery reading in the review | **APPLIED IN PRINCIPLE.** V1.2 §S describes MP-04 as "implemented and reported, not PO-accepted" and never as delivered |
| `V-11` | `JR-05` was withdrawn, yet R1 re-listed it as live | **APPLIED.** Part 3 above dispositions `JR-05` as withdrawn and keeps only its narrow point |
| `V-12` | `PD-2` carried a cost judgement ("the cheaper design") | **APPLIED IN PRINCIPLE.** V1.2 resolves the two-role question by decision (`POB-06`…`POB-08`) with no cost argument used as justification |
| `V-13` | R1's preamble overstates "no PO ruling needed" | **NOT APPLICABLE (review document).** No architecture change implied |
| `V-14` | There are three `D-n` collision sets, not two | **APPLIED.** §W.2 and §D note the collision sets and never treat an architecture ruling as approval |
| `V-15` | The review's classification counting rule is unstated | **NOT APPLICABLE (review document).** V1.2 counts nothing using that rule; its own counts are stated with their basis (§2 of the change log, §Z.3) |

**Tally: 7 applied, 4 applied in principle, 4 not applicable (defects in the review document).** No correction was
applied to a PO decision, and none was used to widen scope.

---

## Part 5 — The nine PO questions (`PD-1`…`PD-9`)

| PD | Question as registered | Status after the baseline | Evidence / where it lands |
|---|---|---|---|
| `PD-1` | Does the hierarchy have a floor level, and are levels per organisation type? | **ANSWERED** | `POB-01`, `POB-02` — four types, floor/room optional; §G.1. (Code already had the levels: `RV-01`.) Residual: stored vocabulary `Q-E` |
| `PD-2` | Are Floor Assistant and Doctor Assistant one role or two? | **ANSWERED — two** | `POB-06`…`POB-08`; §F.2, §F.3, §G.7 |
| `PD-3` | Is effective-dated role change in MVP scope? | **ANSWERED — yes** | `POB-10`, `POB-12`; §G.5, `M-10` |
| `PD-4` | May a patient hold an account, against IAM §3.1? | **ANSWERED — yes, in a separate plane** | `POB-13`, `POB-14`; §I.7, §I.7.4, §W.3 revision note B |
| `PD-5` | Which verification provider, and is verified contact a launch gate? | **PARTLY ANSWERED** | Gate: **answered** — verified contact is required before patient self-service activation (`POB-15`). Provider: **open** (`Q-A`/`B-2`) |
| `PD-6` | May one person hold operational roles in two organisations at once? | **ANSWERED — yes** | `POB-16`; §G.4, §G.8, §G.10 |
| `PD-7` | Is `docs/chatgpt/` a ratified home for planning documents? | **OPEN — OUT OF SCOPE** | Not an architecture question; registered as `Q-B` and routed to a Docs Index task |
| `PD-8` | Must a receptionist membership carry a branch? | **ANSWERED — yes (and the account is optional)** | `POB-05`; `G-I8`, §F.2, §F.4 |
| `PD-9` | (Unregistered) On a replayed provisioning request, refuse or acknowledge? | **ANSWERED — acknowledge and replay** | `POB-17`; §J.2 step 1.5, §J.3. The audit-timing half is answered **technically** by §J.4, not by a new PO ruling |

**Score: 7 answered, 1 partly answered (provider half open), 1 out of scope.** No question was invented as answered,
and none of the answered ones was reopened.

---

## Part 6 — The baseline's ten required reconciliations (baseline §7)

| # | Requirement | Where performed | Verdict |
|---|---|---|---|
| 1 | Incorporate approved organisation types and optional hierarchy | §G.1, §C.7, §F.4 | **DONE** — four types, five levels, per-type optionality, validation policy; the code's existing tables used rather than duplicated |
| 2 | Model Receptionist, Floor Assistant and Doctor Assistant distinctly with assignment scopes | §F.2, §F.3, §F.4, §G.4, §G.7, §L.1 | **DONE** — three distinct roles, scopes as data, `G-I8`/`G-I9` invariants |
| 3 | Represent effective-dated assignments and history | §G.5, §G.5.1, `M-10`, §Q.2, §V | **DONE** — ranges, scheduling transaction, lazy activation, past-date queries, five named tests |
| 4 | Reconcile configurable patient self-service with a distinct patient identity/principal model | §I.7.1–§I.7.4, §F.1, §F.3.1, `M-13`, §W.3 | **DONE** — separate table, plane and namespace; IAM §3.1 reconciled by scope with a proposed revision note |
| 5 | Reconcile one active role per organisation with multiple organisation memberships | §G.4, `G-I1`, `F-I6`, `F-I7`, §G.10 | **DONE** — per-organisation uniqueness, per-person multiplicity, grant filtering by active organisation |
| 6 | Correct role/platform naming inconsistencies | §F.2, §H.6, §K.5, §E.3 | **DONE** — canonical catalogue, three identifiers fixed, `super_admin` confined to the compatibility alias |
| 7 | Resolve migration/package ordering and `staff_users.organization_id` contradictions | §N.2, §N.3, §U.2, §W.2, §G.3 | **DONE** — `M-3` split, `M-6` placed once, nullable-last stated as a security requirement |
| 8 | Specify provisioning idempotency, replay and audit consistency | §J.2, §J.3, §J.4, `M-14` | **DONE** — key required, lookup before policy, effect vs denial audit separated |
| 9 | Correct stale route inventory counts and record their measurement basis | §C.1, §M.1, §Z.3 | **DONE** — 172 (92/80), 36 modules, method and per-verb counts recorded |
| 10 | Resolve remaining contradictions and record decision provenance | §W.1, §W.2, §D.4, change log | **DONE** — every `POB` mapped, every ruling mapped, five new findings, provenance for each |

---

## Part 7 — The internal consistency checks the task required (task §7)

Each row names the check, what was compared, and the result. Where a check found a problem, the problem and its fix
are stated — a clean sheet would be an unverified sheet.

| Check | What was compared | Result |
|---|---|---|
| Role / principal definitions vs permission matrix | §F.2 catalogue vs §F.3 columns vs §G.7 scope table vs §L.1 | **CONSISTENT** — 7 tenant roles in all four; `assistant` appears only as history or the legacy mapping; no matrix role is missing from the catalogue |
| Organisation, branch, floor and room scope | §F.4 vs §G.1 vs §G.7 vs `G-I8`/`G-I9` | **CONSISTENT** — each role's required scope stated once and referenced, not re-specified |
| Patient lifecycle and self-service settings | §I.7.1 vs §I.7.2 vs §I.7.3 vs §R vs §S | **CONSISTENT** — the flag is a column read per request; "disabled" never means deleted in any of the five places |
| Data model, constraints and indexes | §G.2 diagram vs §N.2 migrations vs §G.6 index definitions | **CONSISTENT after one fix** — an early draft of §G.2 omitted `superseded_by_id`; corrected |
| Tenant isolation and server-derived context | §C.5 vs §F.4 rule 4 vs §H.2 vs §L.3 | **CONSISTENT** — the tenant is never taken from the body, and the same rule appears in four places without variation |
| Authentication, tokens, claims and revocation | §H.1 claims vs §H.5 validation steps vs §H.6 identifiers | **CONSISTENT** — `scope`, `ver`/`jti` and `mem` appear in both tables; no claim is used without being issued |
| Effective dating and history | §G.5 vs §G.6 `G-M1` vs §H.2 vs §Q.2 vs §V | **CONSISTENT** — the ordering rule appears with its SQL in §G.6 and as an acceptance criterion in `WPA-14` |
| API routes, examples and error semantics | §J.2 codes vs §J.3 table vs §I.7.3 codes vs §M | **CONSISTENT after one fix** — `403 SELF_SERVICE_DISABLED` was initially only in §I.7.3; it is now also in the §M.4 note on new surfaces. Each error code is used once with one meaning |
| Provisioning transaction and audit behaviour | §J.2 steps vs §J.3 guarantees vs §J.4 classes vs `WPA-8` tests | **CONSISTENT** — the "exactly once" claim is scoped to `(staff_user_id, idempotency_key)` in all four |
| Migration sequence and package dependencies | §N.3 order vs §U.2 tables vs §B.4 sequence vs §W.2 | **CONSISTENT after one fix** — an early draft placed `WPA-7` before `WPA-5` in §B.4; corrected to match §N.3. `M-6` appears in all four with one owner |
| Diagrams, tables, terminology and cross-references | canonical terms; `POB`/`D`/`JR`/`V`/`PD`/`Q`/`B`/`M`/`WPA` identifiers | **CONSISTENT after one fix** — the §G.2 diagram's `doctor_id` initially lacked the "doctor_assistant only" qualifier; corrected. No identifier is defined twice |
| Approval status and authorisation gates | header, §A.1, §B.3 item 5, §W.6 preamble, §Z.4–§Z.5, closing | **CONSISTENT** — the mandated status phrase appears three times and no section claims approval, acceptance, implementation or verification |

**One canonical term per concept, verified by search rather than by eye:** `amsdp_admin` (never `super_admin` except
as the legacy alias); "organisation" in prose with `organization_id` in identifiers; `branch`, `floor`, `room`;
"patient account" (never "patient user"); `assignment` for a membership's role in force; `scheduled` / `active` /
`ended` / `revoked` for assignment state; and the `.clinerules` §7 evidence states only.

---

## Part 8 — Stop

This matrix is coverage evidence. It approves nothing, authorises nothing and starts nothing.

**Architecture V1.2 remains `REVISED — AWAITING PRODUCT OWNER APPROVAL`.** `WPA-1` remains gated on that approval.
The open matters are `Q-A`…`Q-K` (V1.2 §W.6); none of them blocks **review**, and each states what it does block.

**End of matrix.**