# AMSDP — Architecture V1.3: PO Decision and Review Reconciliation Matrix

**Document ID:** `AMSDP_Architecture_V1.3_PO_Decision_and_Review_Reconciliation_Matrix`
**Version:** 1.0
**Date:** 2026-12-10
**Author:** Cline (agent), on the Windows development workstation
**Subject:** `docs/architecture/AMSDP_RBAC_Multi_Tenancy_and_Self_Service_Onboarding_Architecture_V1.3.md` (Revision 4)
**Predecessor of this document:** `docs/architecture/AMSDP_Architecture_V1.2_PO_Decision_and_Review_Reconciliation_Matrix_V1.0.md` — **not superseded, not superseding**
**Change log this matrix accompanies:** `docs/architecture/AMSDP_Architecture_V1.2_to_V1.3_Change_Log.md`
**Status:** **`AUTHORED — EVIDENCE OF A DOCUMENTATION ACT ONLY`**
**Authority:** none. This matrix **reconciles**; it approves nothing and decides nothing.

---

## 1. Purpose, scope and method

### 1.1 What this matrix is for

The V1.2 matrix reconciled Architecture V1.2 against the approved baseline. This matrix does the **same test for the
delta**: it asks, decision by decision, whether the four corrections this revision applies (`A` membership lifecycle,
`B` patient contact verification, `C` provisioning idempotency and retention, `D` suspension / revocation / history)
**kept every approved decision intact**, and it records exactly which parts of which decisions now depend on a
registered open matter.

It is deliberately **not** a restatement of the V1.2 matrix and it does not re-audit the parts of the architecture the
four corrections do not touch. Where V1.2's verdict stands unchanged, this matrix says so in one line.

### 1.2 What was reconciled, and against what

| Reconciled | Against | Where |
|---|---|---|
| 26 consolidated Product Owner decisions, `POB-01`…`POB-26` | `docs/decisions/AMSDP_Owner_Decisions_Baseline_10_December_2026_V1.0.md` | §3 |
| The four corrections `A`–`D` of this revision | the decisions each one touches | §4 |
| The 8 architecture rulings, `D-1`…`D-8` | V1.3 §W.2 | §5 |
| The 8 sub-decisions the baseline answered, `D-5.1`…`I-2` | V1.3 §W.2 | §6 |
| The 13 open matters, `Q-A`…`Q-M` | V1.3 §W.6 | §7 |

### 1.3 Verdict vocabulary

| Verdict | Meaning |
|---|---|
| `REFLECTED` | The decision is satisfied in V1.3, and this revision did not have to change anything for it |
| `REFLECTED — REPAIRED` | V1.2 **could not** keep the decision as written; V1.3 changes the design so that it can. The repair is named |
| `REFLECTED — OPEN ITEM` | The decision is satisfied, but a registered open matter (`Q-*`) limits a defined part of it. The limit is named |
| `NARROWED` | The decision is satisfied in a weaker form than approved | 
| `GAP` | The decision is not satisfied |

**No row in §3 is `NARROWED` or `GAP`.** If a reviewer finds one, that is a defect in V1.3 and the finding is more
important than this matrix's verdict.

### 1.4 Precedence and evidence level

The baseline governs; this matrix is a reading of V1.3 against it and has **no authority of its own**. Every location
cited was opened in V1.3 in this session. **Nothing was run**: no code, no migration, no query, no service, no test,
no deployment. This matrix is therefore **`DESIGNED · STATIC ONLY · NOT TESTED · NOT VERIFIED · NOT ACCEPTED`**, and it
cannot convert a documented statement into a verified one (`.clinerules` §7).

---

## 2. Verdict summary

| Verdict | Count | Decisions |
|---|---|---|
| `REFLECTED` | 18 | `POB-01`…`POB-08`, `POB-11`, `POB-14`, `POB-16`, `POB-18`, `POB-19`, `POB-21`…`POB-25` |
| `REFLECTED — REPAIRED` | 3 | `POB-09`, `POB-12`, `POB-17` |
| `REFLECTED — OPEN ITEM` | 5 | `POB-10`, `POB-13`, `POB-15`, `POB-20`, `POB-26` |
| `NARROWED` | **0** | — |
| `GAP` | **0** | — |
| **Total** | **26** | |

**Reading the summary.** The three `REPAIRED` rows are the point of this revision: in each one V1.2 asserted the
decision while describing a mechanism that could not keep it. The five `OPEN ITEM` rows are not defects introduced by
V1.3 — they are places where the **baseline itself** does not settle a sub-question, and V1.3 registers them
(`Q-*`) instead of guessing.

---

## 3. The 26 decisions, decision by decision

| Decision | The requirement | Where V1.3 satisfies it | Verdict | What V1.3 changed, or the open limit |
|---|---|---|---|---|
| `POB-01` | Four organisation types | §G.1, §C.7 | `REFLECTED` | untouched by the four corrections |
| `POB-02` | Organisation → branch → floor → room, optional per type | §G.1, §C.7, §F.4 | `REFLECTED` | untouched; `M-11`'s scope columns are unchanged |
| `POB-03` | Organisation Admin is organisation-wide and holds no platform or clinical reach | §F.2, §F.4, §L.1 | `REFLECTED` | the suspension control (§G.5.2) is tenant-scoped, so it grants no platform reach |
| `POB-04` | Branch/Facility Admin is limited to its assigned branch | §F.2, §F.4, §G.7 | `REFLECTED` | unchanged; `M-11`'s branch check is the same one |
| `POB-05` | Receptionist is optional, branch-scoped, reassignable, with history kept | §F.2, §F.4, `G-I8`, §G.7, §L.1 | `REFLECTED` | "history kept" is now *specified* rather than asserted: a branch move is transition `T3`, and the prior value is written to the audit before the row changes (§G.5.3) |
| `POB-06` | Floor Assistant is branch + floor scoped, over floor queues | §F.2, §F.3, §G.7, `T-21` | `REFLECTED` | untouched |
| `POB-07` | Doctor Assistant is scoped to the assigned doctor, branch and floor | §F.2, §F.3, §G.7 | `REFLECTED` | untouched |
| `POB-08` | Distinct assistant roles; operational is not clinical | §F.3, `F-I5`, §G.7, §V | `REFLECTED` | untouched |
| `POB-09` | One active operational role per person per organisation | `G-I1`, `F-I6`, §J.6 | `REFLECTED — REPAIRED` | V1.2 rested uniqueness on a partial index over `status='active'`, a label it also admitted can go stale. V1.3 makes the **serialised overlap check** the control and the index a belt (`A-01`); it also states that **suspension does not create a second role and does not free the managed slot** (`D-03`) |
| `POB-10` | Effective-dated changes, with no early activation | §G.5, `F-I9`, `M-10`, `T-22` | `REFLECTED — OPEN ITEM` | the four transitions `T1`–`T4`, the derived label and the suspension control are now explicit (`A-04`, `A-07`, `D-02`). **`Q-M`** still asks whether the MVP *surfaces* suspend/lift; `POB-10` itself is satisfied either way |
| `POB-11` | Multiple staff per role | `G-I10` | `REFLECTED` | untouched |
| `POB-12` | Assignment records and retained history | §G.5, §G.2 | `REFLECTED — REPAIRED` | V1.2 said the row is "never rewritten", which a lifecycle needs to violate. V1.3 separates **write-once facts** from **lifecycle metadata** written only by `T1`–`T4`, keeps history in three layers (append-only audit, suspension windows, effective ranges) and states the three kinds of prior value explicitly (§G.5.4, `A-05`, `A-06`, `A-08`) |
| `POB-13` | Configurable patient accounts and self-service; disable is not erase | §I.7.1–§I.7.3, §F.1, §R | `REFLECTED — OPEN ITEM` | verification is now one statement in one transaction (`B-01`, `B-02`) and disabling still writes no delete. **`Q-K`** asks whether a self-service-disabled organisation still offers the *verification* step to staff-assisted flows |
| `POB-14` | Patient privacy boundary — no clinical access | §F.3.1, §I.7, `TP-6`, `T-24` | `REFLECTED` | `B-03` states one challenge table with two owners (`owner_kind` + exclusive-owner `CHECK`) and one live challenge per owner; a **patient** challenge yields a `patient_accounts` activation and carries no staff role and no clinical capability |
| `POB-15` | Provider-independent verification; mobile preferred, email for the MVP; verified contact before activation; staff-assisted flows unblocked | §I.3, §I.5, §I.7.1, §J.5 | `REFLECTED — OPEN ITEM` | patients now use the **same** challenge mechanism as staff, with the `pending_verification` predicate and the one-statement invariant (`B-01`…`B-04`). **`Q-A`** (which provider), **`Q-G`** (BMDC as gate or record) and **`Q-K`** (staff-assisted verification when self-service is off) remain open, exactly as V1.2 left them |
| `POB-16` | Cross-organisation work, per-tenant permissions, no carry-over | §G.4, §G.8, `F-I7`, §G.10 | `REFLECTED` | untouched; the `M-2` backfill guard changed from `ON CONFLICT` to `WHERE NOT EXISTS` (`A-12`) because the conflict clause had no index to fire on |
| `POB-17` | Provisioning idempotency, replay, `409` on payload change, exactly-once effects | §J.2, §J.3, `M-14`, `T-23` | `REFLECTED — REPAIRED` | V1.2 gave the store an `expires_at` and "expiry housekeeping", which admits deleting a successful record — the guarantee `POB-17` requires. V1.3 removes the column, the timer and the delete path; scopes the key `(staff_user_id, operation, idempotency_key)`; canonicalises the **validated** payload; prunes only the response *body* (`C-01`…`C-10`). **`Q-L`** asks how long a body is kept and does not affect the guarantee |
| `POB-18` | Scoped roles: a name alone grants nothing | §F.4, §F.2 rule 3, `F-I4` | `REFLECTED` | untouched |
| `POB-19` | Platform/tenant separation | §F.1, §F.6, §K.1, §L.2, `D-1`/`D-3` | `REFLECTED` | the idempotency store is tenant-facing data and `C-05` lists `organization_id` among its columns, so the separation holds for the new table too |
| `POB-20` | `ROLE_AMSDP_ADMIN` / `amsdp_admin` / **AMSDP Admin**, in separate namespaces | §F.2, §H.6, §K.5 | `REFLECTED — OPEN ITEM` | untouched by the corrections. **`Q-D`** (does `amsdp_admin` outrank `org_admin`, and may it appoint one?) is still open, carried from V1.2 |
| `POB-21` | `branch_admin` is not a managed-organisation role | §G.6 | `REFLECTED` | `D-03` confirms a suspension does not change which roles count as managed — the rule still covers `org_admin` and `amsdp_admin` only |
| `POB-22` | Tenant username globally unique | §I.6, §H.6 | `REFLECTED` | untouched |
| `POB-23` | Mobile optional; email is the MVP alternative | §I.2, §I.6 | `REFLECTED` | untouched; which channel actually exists is still `Q-A`, and §I.5's rule refuses rather than silently succeeding when none does |
| `POB-24` | Re-login on expiry in the MVP; freshness and revocation kept | §H.5 | `REFLECTED` | `D-04` adds a *clarification*, not a narrowing: a suspension is enforced by re-resolving the membership on every request, so `ver` is **not** bumped — and the session still resolves to nothing while suspended |
| `POB-25` | Alias removal only after one full token lifetime **with evidence** | §H.6, §K.5 | `REFLECTED` | untouched; `M-9a` still creates the new index before dropping the old |
| `POB-26` | BMDC for doctors; no general staff proofing | §G.8, §I.8 | `REFLECTED — OPEN ITEM` | untouched. **`Q-G`** (gate or record?) is still open, and V1.3 keeps the field validated, stored and displayed without blocking doctor creation |

**Conclusion of §3.** All 26 decisions survive the four corrections. Three of them (`POB-09`, `POB-12`, `POB-17`)
**required** the correction: V1.2 asserted each decision while describing a mechanism that could not keep it, and V1.3
changes the mechanism rather than the decision. Five carry a registered open sub-question that comes from the baseline,
not from this revision.

---

## 4. The four corrections, reconciled claim by claim

Each table lists **what V1.3 now settles**, the decisions that claim touches, the verdict, and the change-log entry
that records it. A reader who wants to check one line should read the change-log entry and then the V1.3 section named
there.

### 4.1 Correction A — the membership lifecycle

| # | The claim V1.3 now settles | Decisions touched | Verdict | Recorded as |
|---|---|---|---|---|
| A/1 | `status` is a **derived label** and can never grant access; the single predicate is the authority and does not mention `status` | `POB-09`, `POB-10` | `REFLECTED — REPAIRED` | `A-01`, `A-04`, `A-07` |
| A/2 | Uniqueness is enforced by the **serialised overlap check under the person-row lock** — the only mechanism that can see future ranges — with the partial unique index demoted to a belt | `POB-09` | `REFLECTED — REPAIRED` | `A-01`, `A-08` |
| A/3 | **Assignment facts are write-once; lifecycle metadata is written only by `T1`–`T4`**, and the append-only audit holds the prior value of every such write | `POB-12`, `POB-05` | `REFLECTED — REPAIRED` | `A-03`, `A-05`, `A-06`, `A-09` |
| A/4 | Exactly **four transitions**; a cancellation restores the predecessor's planned end from the audit; **a natural end is not an act and writes no audit event**; **nothing happens at the effective instant** — intent is audited at `T`, the outcome lives in the data | `POB-10`, `POB-12` | `REFLECTED` | `A-08`, `A-09` |
| A/5 | **Five states**, of which three are time-relative and two are terminal facts; `reconcile_membership_status` is close-then-promote, idempotent, and **cannot grant or withhold access** | `POB-10`, `POB-12` | `REFLECTED` | `A-09`, `A-10` |
| A/6 | A suspended or revoked membership fails **on the next request**, with a refusal that concerns the caller's own session rather than acting as an existence oracle | `POB-24`, `POB-09` | `REFLECTED` | `A-02` |
| A/7 | The membership backfill is **re-runnable** (`WHERE NOT EXISTS`), and every row it inserts passes through the reconciler, so it changes no label | `POB-16` | `REFLECTED` | `A-12` |
| A/8 | Capability discovery returns **memberships, their effective capabilities and their scope**, consistent with the predicate | `POB-18` | `REFLECTED` | `A-11` |

### 4.2 Correction B — patient contact verification

| # | The claim V1.3 now settles | Decisions touched | Verdict | Recorded as |
|---|---|---|---|---|
| B/1 | For a patient, `contact_verified_at` and `status='active'` are written by **one statement in one transaction**, with `status='pending_verification'` **in the predicate** — so neither "active but unverified" nor "verified but inactive" can exist | `POB-13`, `POB-15` | `REFLECTED` | `B-01`, `B-02` |
| B/2 | `contact_verified_at` has **exactly one writer**; no default, no seed and no endpoint sets it | `POB-15` | `REFLECTED` | `B-02`, `B-04` |
| B/3 | **One challenge table with two owners**, an exclusive-owner `CHECK`, and one live challenge per owner, staff or patient | `POB-15`, `POB-14` | `REFLECTED` | `B-03` |
| B/4 | **The organisation is on the account, never on the request** — a challenge issued through organisation A can only activate organisation A's account — and patient-record linkage happens **at or after completion**, because the matching rule needs the verified identifier | `POB-13`, `POB-14` | `REFLECTED` | `B-05` |

**What is still open inside B:** which provider exists (`Q-A`), whether BMDC gates doctor activation (`Q-G`), and
whether a self-service-disabled organisation still offers the verification step (`Q-K`). None of the three changes
the pairing invariant above; each changes only whether the flow can be *exercised*.

### 4.3 Correction C — provisioning idempotency and retention

| # | The claim V1.3 now settles | Decisions touched | Verdict | Recorded as |
|---|---|---|---|---|
| C/1 | **No `expires_at`, no timer, no housekeeping job and no delete path.** A successful row is never removed | `POB-17` | `REFLECTED — REPAIRED` | `C-05`, `C-09` |
| C/2 | The guarantee is **stated so it can be tested**: at most one organisation per `(person, operation, key)`, the result is reproducible, and a refusal is never replayed as a success | `POB-17` | `REFLECTED — REPAIRED` | `C-06` |
| C/3 | The hash is taken over the **canonical form of the validated payload** — sorted keys, NFC strings, absent distinguished from explicit `null`, unknown fields rejected before hashing | `POB-17` | `REFLECTED` | `C-07` |
| C/4 | The key is scoped to **(person, operation, key)** with `operation` a **closed token set**, so a route rename cannot orphan stored keys and one endpoint's result cannot replay another's | `POB-17`, `POB-16` | `REFLECTED` | `C-04`, `C-08` |
| C/5 | The key is **reserved in the same transaction as the creation**, so a failure leaves no idempotency row; two concurrent identical submissions cannot both insert | `POB-17` | `REFLECTED` | `C-02`, `C-03` |
| C/6 | Retention touches the **body only**; the replay is reconstructed from `organization_id` when the body was pruned, and a pruned replay still creates nothing | `POB-17` | `REFLECTED — REPAIRED` | `C-01`, `C-09` |

**What is still open inside C:** `Q-L` — how long the echoed body is kept. The design is correct for **any** value,
including "forever", which is the current behaviour: no pruning job exists.

### 4.4 Correction D — suspension, revocation and history

| # | The claim V1.3 now settles | Decisions touched | Verdict | Recorded as |
|---|---|---|---|---|
| D/1 | Suspension is a **separate control keyed on (person, organisation)**, not a state of the assignment row, so it **outlives** the row it was applied to and a successor is suspended too | `POB-10`, `POB-09` | `REFLECTED` | `D-01`, `D-02` |
| D/2 | A suspension **does not free the managed slot** and does not create a second operational role | `POB-09`, `POB-21` | `REFLECTED` | `D-03` |
| D/3 | Sessions are **not destroyed** and `ver` is **not bumped**: the membership is re-resolved on every request, so a suspended person resumes on lift without a forced re-login, and a revoked person's session resolves to nothing | `POB-24` | `REFLECTED` | `D-04`, `A-10` |
| D/4 | Revocation is immediate and explicit (`effective_to`, `revoked_at`), while revocation of a **planned** change is a cancellation restored from the audit — two different acts, never confused | `POB-12`, `POB-10` | `REFLECTED` | `A-09`, `D-02` |
| D/5 | The rollback row records the trap: **dropping `M-10a` silently lifts every suspension — access restored, not removed** | `.clinerules` §15, §13.5 (governance, not a `POB`) | `REFLECTED` | `D-05` |

**What is still open inside D:** `Q-M` — whether the MVP console surfaces suspend/lift. The control exists
server-side regardless; only the UI question is open, and no unbuilt capability is claimed.

---

## 5. The eight architecture rulings

The `D-1`…`D-8` rulings of 2026-12-09 remain **technical** rulings in force. The baseline's caveat is preserved: they
are **not** a record of approval of any architecture version, and approving V1.3 is a separate act again.

| Ruling | The requirement | Where V1.3 satisfies it | Verdict | Note |
|---|---|---|---|---|
| `D-1` | Remove `org.create` from `org_admin`; `POST /api/v1/orgs` is platform-only | §F.3, §J.1, E-1 | `REFLECTED` | correction C changes only the endpoint's **mechanics** (idempotency steps 1.5 and 5.5), never **who may call it** |
| `D-2` | Refuse platform clinical creation; support only through an authorised mechanism | §K.1, §K.4, `F-I3` | `REFLECTED` | untouched |
| `D-3` | Separate platform identity plane (`platform_users`, `scope`, separate secret) | §F.1, §G.9, `M-5` | `REFLECTED` | untouched; `amsdp_admin` still holds no platform capability |
| `D-4` | `staff_users.organization_id` becomes nullable, **last** | §G.3, `M-6`, §N.3 | `REFLECTED` | `M-6` unchanged; `D-03`/`X-04` add a table, not a second tenant column |
| `D-5` | Verified email/mobile become login identifiers; username keeps working | §I.6, `M-3b` | `REFLECTED` | correction B extends the same discipline to the patient plane without granting a patient a staff identifier |
| `D-6` | `ver` + `jti` | §H.5, `M-3a`, `M-8` | `REFLECTED` | `D-04` clarifies that a **suspension** does not bump `ver`; revocation still works through `jti` and the per-request membership re-read |
| `D-7` | Rename to AMSDP Admin in three reversible stages | §K.5, `M-9a` | `REFLECTED` | untouched; the create-before-drop ordering of `M-9a` still stands |
| `D-8` | One managed organisation, many work memberships, **database-enforced** | §G.6, `M-9` | `REFLECTED` | `M-9`'s partial unique index stands; `A-01` states that the serialised check is what makes it *true*, and `D-03` states that a suspension does not release the slot |

---

## 6. The eight sub-decisions the baseline answered

These were V1.1's open questions; the baseline answers all eight, and V1.3 **inherits every answer unchanged**. They
are listed so a reviewer can see that none of the four corrections reopened one.

| ID | Answer in force | Provenance | V1.3 status |
|---|---|---|---|
| `D-8.1` | `branch_admin` is **not** a managed-organisation role | `POB-21` | `CONFIRMED` — `D/2` in §4.4 restates it |
| `D-8.2` | **BMDC number** upgrades doctor proofing; nothing general in the MVP | `POB-26` | `CONFIRMED` — `Q-G` asks whether it *gates*, which the baseline never said |
| `D-5.1` | `staff_users.username` is **global** | `POB-22` | `CONFIRMED` |
| `D-5.2` | Mobile is **optional**; email is the MVP channel | `POB-23`, `POB-15` | `CONFIRMED` |
| `D-6.1` | **Re-login** on expiry, with freshness and per-session revocation | `POB-24` | `CONFIRMED` — `A-10`/`D-04` explain why suspension is not an expiry |
| `D-7.1` | **`ROLE_AMSDP_ADMIN` / `amsdp_admin` / AMSDP Admin** | `POB-20` | `CONFIRMED` |
| `D-7.2` | Legacy alias removed **after one full maximum token lifetime, with evidence** | `POB-25` | `CONFIRMED` — still the *timing* question only; the capability question stays `Q-D` |
| `I-2` | Separate platform and tenant username namespaces | `POB-20` | `CONFIRMED` |

---

## 7. The 13 open matters, and what the corrections changed about them

V1.2 registered eleven (`Q-A`…`Q-K`). V1.3 registers **thirteen**: `Q-L` and `Q-M` are new and are new *because* of the
corrections, not because the design grew. The other eleven are unchanged in substance.

| ID | The question, in one line | Correction that touches it | Status | What it blocks |
|---|---|---|---|---|
| `Q-A` | Which email/SMS provider, with which credentials and coverage? | `B` (verification flow) | `OPEN` — correctly registered | only the `VERIFIED` state of `WPA-7`/`WPA-15` |
| `Q-B` | Is `docs/chatgpt/` a ratified home for planning documents? | none | `OPEN` — a documentation-placement question, outside this architecture | nothing here |
| `Q-C` | Which existing `assistant` row becomes `floor_assistant`, and which `doctor_assistant`? | `A` (lifecycle) touches the rows it rewrites | `OPEN` | `WPA-14`'s completion; `M-12` |
| `Q-D` | Does `amsdp_admin` outrank `org_admin`, and may it appoint or revoke one? | none | `OPEN` — V1.1 mislabelled it as `D-7.2`; the baseline does not answer it | `WPA-6`'s **acceptance**, not its implementation |
| `Q-E` | What does `organizations.facility_type` actually store? | none | `OPEN` — no database was queried | `WPA-14`'s per-type policy, if the vocabulary differs |
| `Q-F` | Add the exclusion constraint (`btree_gist`), or decline it explicitly? | `A` — it is the strength of the overlap guarantee | `OPEN` | the *strength* of `G-I1`, not the design |
| `Q-G` | Is BMDC a **gate** on doctor activation or a **record** of proofing? | `B` (proofing path) | `OPEN` | the shape of doctor onboarding |
| `Q-H` | Is a cross-organisation patient identity wanted? | none | `OPEN` — deferred by §S | a future patient-identity decision |
| `Q-I` | Is a dedicated test database authorised? | none | `OPEN` — `.clinerules` §13.5 requires a reviewed plan | **all** database-backed test execution |
| `Q-J` | Are the two data acts (`M-2`, `R-2`/`M-12`) authorised, and in what order? | `A` (`M-2` guard) | `OPEN` | `WPA-4`, `WPA-6`, `WPA-14` completion |
| `Q-K` | Does a self-service-disabled organisation still offer staff-assisted **verification**? | `B` | `OPEN` — carried from V1.2 | the shape of staff-assisted registration |
| `Q-L` | **How long is the provisioning response body retained?** | `C` | **`NEW` in V1.3** — `OPEN` | nothing: the exactly-once guarantee holds for any value |
| `Q-M` | **Does the MVP console surface suspend / lift?** | `D` | **`NEW` in V1.3** — `OPEN` | the admin UI shape and one endpoint, not the data model |

**None of the thirteen blocks the review of this architecture.** Each row states what it blocks so the Product Owner
can approve V1.3 while knowing exactly which package each question gates. Two of them (`Q-L`, `Q-M`) exist because
corrections `C` and `D` were honest about what the baseline does **not** settle; inventing an answer would have been
the failure, not registering the question.

---

## 8. What this matrix does not certify

- **It does not approve V1.3.** Approval is the Product Owner's act and is recorded in §9, not here.
- **It does not verify runtime behaviour.** No code was run, no migration applied, no database read, no service called,
  no test executed, no deployment performed. Every verdict here is a **reading of a document**.
- **It does not re-audit what the corrections did not touch.** For those sections the V1.2 matrix's verdicts stand; this
  matrix asserts only that the four corrections left them alone.
- **It does not supersede the V1.2 matrix.** Both documents exist and say different things about different revisions.
  A reader needing the V1.2 reconciliation must read the V1.2 matrix.
- **It does not certify a package as ready.** `WPA-1` remains unauthorised, and every work package keeps its own gates,
  data-act approvals and test obligations (`Q-I`, `Q-J`).
- **It does not close any open matter.** §7 reproduces them; only the Product Owner closes one.

---

## 9. Product Owner acceptance

A reviewer can accept the architecture by initialling the statements they agree with. This block is **blank on
purpose** — an agent must not fill a signature line.

| # | Statement to be accepted | Initials / date |
|---|---|---|
| 1 | The four corrections `A`–`D` are the **complete** set of changes V1.3 was asked to make | ______ |
| 2 | Correction `A` resolves the lifecycle ambiguity: derived label, four transitions, one predicate, suspension separate (`§G.4`–`§G.5.2`) | ______ |
| 3 | Correction `B` resolves the patient ambiguity: verification and activation are one statement in one transaction (`§I.3`, `§I.7.5`) | ______ |
| 4 | Correction `C` resolves the idempotency ambiguity: canonical payload, triple scope, **no `expires_at` and no delete path**, body-only retention (`§J.3`–`§J.3.3`) | ______ |
| 5 | Correction `D` resolves the suspension/history ambiguity: slot-keyed suspension, `M-10a`, no managed-slot release, sessions not destroyed (`§G.5.2`, `§H.5`) | ______ |
| 6 | All 26 `POB` decisions remain satisfied — 18 `REFLECTED`, 3 `REFLECTED — REPAIRED`, 5 `REFLECTED — OPEN ITEM`, none narrowed, none missing (§3) | ______ |
| 7 | The three `REPAIRED` verdicts (`POB-09`, `POB-12`, `POB-17`) are iterations of **mechanism**, not changes of decision | ______ |
| 8 | The two new open matters `Q-L` and `Q-M` are correctly registered rather than silently decided (§7) | ______ |
| 9 | No `POB` decision was changed, added or re-interpreted by this revision | ______ |
| 10 | The Docs Index omission is understood: V1.3 and its three companion documents are **not yet indexed**, and an index task is required after this review (§8 of the change log, `§Z.4` of V1.3) | ______ |
| 11 | V1.0, V1.1 and V1.2 remain unmodified in the tree | ______ |

**Decision:**  ☐ `APPROVED`   ☐ `APPROVED WITH AMENDMENTS` (listed below)   ☐ `REJECTED` (reasons below)

**Amendments, conditions or reasons:**

```
(Product Owner to complete)




________________________________________          ____________________
Product Owner signature                          Date
```

---

## 10. Stop

This matrix is evidence of a **documentation act and of a reading**. It confers no approval, authorises no
implementation, migration, data act, deployment or publication, and closes no open matter.

Until the Product Owner completes §9, V1.3 stays **`REVISED — AWAITING PRODUCT OWNER APPROVAL`**, `WPA-1` stays
unauthorised, `Q-L` and `Q-M` stay open, and the Docs Index keeps recording an earlier revision as current for this
architecture.

**End of document.**
