# AMSDP — VS-01 Implementation Report V1.0
## Identity, Tenant Context, Authorization and Denial-Audit Foundation

| Field | Value |
|---|---|
| **Document ID** | `AMSDP_VS-01_IMPLEMENTATION_REPORT_V1.0` |
| **Task ID** | `AMSDP-VS-01-IMPLEMENTATION-01` |
| **Version** | 1.0 |
| **Date** | 11 December 2026 |
| **Author** | Cline (agent), Windows development workstation, `E:\amsdp` |
| **Slice** | **VS-01** — Identity, tenant context, authorisation matrix and denial-audit foundation (`docs/plan/AMSDP_Numbered_Vertical_Slice_Task_List_V1.0.md` §6) |
| **Final status** | **`BLOCKED`** |
| **Implementation started** | **NO** — zero application files created or changed, zero tests written, zero migrations created or applied, zero database writes, zero protected frontend files touched |
| **Evidence level** | `GATES VERIFIED (read-only, direct) · NOTHING IMPLEMENTED · NO TEST EXECUTED · NOT VERIFIED · NOT ACCEPTED` |
| **PO acceptance** | **NOT ACCEPTED** — only the Product Owner may declare acceptance (§17) |

> ### The finding in one paragraph
>
> **The task's own stop condition has been met.** Instruction §2 requires implementation to stop before any file is
> changed if `GATE-ARC` or `GATE-WPA1` has not passed. Both are unpassed, and neither is a matter of interpretation:
> the governing architecture is self-declared **`REVISED — AWAITING PRODUCT OWNER APPROVAL`**, its Product Owner
> acceptance block is blank *on purpose*, and **no route inventory exists anywhere in the tree**. No VS-01 code was
> written. This report records the gate verification, the exact evidence for each gate, and the precise list of what
> the Product Owner must sign or authorise before implementation can begin.

---

## 1. Task ID and final status

**Task ID:** `AMSDP-VS-01-IMPLEMENTATION-01`.

**Final status:** **`BLOCKED`**, in the vocabulary of instruction §9 — *"a required gate or dependency is missing."*

| Status | Claimed? | Reason |
|---|:--:|---|
| `BLOCKED` | **YES** | `GATE-ARC` and `GATE-WPA1` are unpassed; `GATE-TESTDB` is partial; `GATE-MIG` has nothing approved; `GATE-PROTECTED-FE` is not granted. §3 below states each one with its evidence. |
| `IMPLEMENTED` | NO | No code change was made. The only file this task created is this report. |
| `TESTED` | NO | No VS-01 test was written or executed. No existing suite was run either. |
| `VERIFIED` | NO | Nothing in VS-01 exists to verify. Gate *status* was verified; VS-01 behaviour was not. |
| `ACCEPTED` | NO | Product Owner act only. Not requested, not implied. |

**Nothing in this report should be read as progress on VS-01.** The task's final instruction — *"Do not claim that
implementation has started when it has not"* — is the rule this report follows.

---

## 2. Starting and ending Git identifiers

### 2.1 Starting state

| Measurement | Value | Command |
|---|---|---|
| Repository root | `E:/amsdp` | `git rev-parse --show-toplevel` |
| Branch | `hackathon-mvp` | `git rev-parse --abbrev-ref HEAD` |
| HEAD at task start | `4e1efe16bdb1df350d9a4b34d9f8ab0ac487727a` | `git rev-parse HEAD` |
| `origin/hackathon-mvp` at task start | `4e1efe16bdb1df350d9a4b34d9f8ab0ac487727a` — **identical to HEAD** | `git ls-remote origin hackathon-mvp` |
| Working tree | **not clean**: 6 modified, 26 untracked path entries (32 total) | `git status --porcelain=v1` |
| Tracked diff | 6 files, **+160 / −53** | `git diff --stat` |
| Ubuntu host (`192.168.68.108`) | `shomonrobie-H81M-DS2`, branch `hackathon-mvp`, HEAD `90a081fb171e0d5bf826dc6b1bf767b2506e1b1d` | see §11.3 |
| Ubuntu host distance from published HEAD | **7 commits behind** | `git rev-list --count 90a081fb171e0d5bf826dc6b1bf767b2506e1b1d..HEAD` |

### 2.2 Ending state

| Measurement | Value |
|---|---|
| HEAD at task end | `4e1efe16bdb1df350d9a4b34d9f8ab0ac487727a` — **unchanged** |
| Commits created by this task | **0** |
| Push / merge / deployment / restart | **none** (`git ls-remote` still reports `4e1efe1…`) |
| Files added by this task | `1` — this report |
| Files modified by this task | `1` — `docs/governance/AMSDP_Docs_Index_V1.0.md` (additive index registration, `.clinerules` §12) |
| Files deleted by this task | **0** |

**Why the tree was not clean at the start, and why that is preserved.** The 6 modified and 26 untracked entries belong
to other work packages in flight (the public-website work, the architecture V1.2/V1.3/V1.3.1 documentation chain, the
PO baseline, the Task List, `docs/po-recovery/`). `.clinerules` §9 and §14.2 forbid discarding them to tidy the tree.
Nothing in this task reverted, staged, committed, moved or edited any of them. §16 lists the tree at completion.

> **Correction (2026-12-11).** The phrase *"other work packages in flight"* is corrected: those packages are **earlier turns of this same delegation loop, written by Cline**, which is the only worker in this repository (`.clinerules` §14). No external contributor is involved, and nothing in the list should be read as someone else's work awaiting collection. See **Amendment A-1** at the end of this report and `docs/audit/AMSDP_Working_Tree_Change_Inventory_11_December_2026_V1.0.md`.

---

## 3. Verified prerequisite gates and evidence

Instruction §2 requires the actual status of six gates to be established **before any file is changed**, and states the
stop rule in its own words:

> *"**If GATE-ARC or GATE-WPA1 has not passed, stop before implementation.** Report the exact missing approval or
> deliverable. Do not repeat the general codebase analysis. Do not create another architecture version."*

Each gate is verified below by a direct read of the artefact that governs it — not by inference from the existence of a
document or of code. Status vocabulary: `PASSED` only on a **separate, explicit Product Owner act for that gate**
(Task List §4).

| Gate | Status | Decisive evidence |
|---|---|---|
| **GATE-ARC** | **NOT PASSED** | Architecture V1.3.1 self-declares `REVISED — AWAITING PRODUCT OWNER APPROVAL`; its PO acceptance block is blank *on purpose*; the Docs Index contains **0** occurrences of `V1.3.1`; no approval record exists in `docs/decisions/`. |
| **GATE-WPA1** | **NOT PASSED** | **No route inventory exists.** No file in `docs/` is an inventory/route/WPA deliverable; no content anywhere matches a route→capability→tenant-source table. The architecture states `WPA-1` is gated and unauthorised. |
| **GATE-TESTDB** | **NOT PASSED (partial)** | `amsdp_test` **exists** on the Ubuntu host (verified read-only) and the three-key fail-safe harness exists in code — but the database is owned by `amsdp`, the **same role that owns the application database**, so the *least-privilege* element is unmet, and no Product Owner approval of a test database for VS-01 is recorded. |
| **GATE-MIG** | **NOT PASSED** | No migration is approved, and none was requested: no schema change is proposed by this report (§6). |
| **GATE-IMPL** | **RECEIVED** | This instruction, `AMSDP-VS-01-IMPLEMENTATION-01`. It authorises VS-01's scope **subject to the other gates**; it does not substitute for `GATE-ARC` or `GATE-WPA1`. |
| **GATE-PROTECTED-FE** | **NOT PASSED** | Not granted by this instruction. It is required by VS-01 §P11 for any edit to `AppShell.js` or `pages/login.js`, and six owner/other-package frontend files already carry uncommitted work (§13). |

### 3.1 `GATE-ARC` — Architecture approval: **NOT PASSED**

**What the gate requires** (Task List §4.1, line 135): *"the Product Owner approves a **further-revised** architecture
that incorporates the eight §5 rulings and performs the ten §7 reconciliations of the baseline"*. Task List §4.3 (line
159): *"`GATE-ARC` precedes everything."*

**Evidence 1 — the architecture's own status line.**
`docs/architecture/AMSDP_RBAC_Multi_Tenancy_and_Self_Service_Onboarding_Architecture_V1.3.1.md`, header:

- line 12: `**Status:** **REVISED — AWAITING PRODUCT OWNER APPROVAL**`
- line 14: `**Evidence status:** DESIGNED · STATIC ONLY · NOT TESTED · NOT VERIFIED · NOT ACCEPTED`
- line 15: `**Implementation:** IMPLEMENTATION: NOT AUTHORIZED — no package in this document may start before separate Product Owner approval, and approval of V1.3.1 is not that approval`

**Evidence 2 — the Product Owner acceptance block is empty, by design.**
`docs/architecture/AMSDP_Architecture_V1.3.1_PO_Review_Reconciliation_Matrix_V1.0.md`, §8 "Product Owner acceptance"
(lines 203–234):

- lines 205–206: *"This block is **blank on purpose** — an agent must not fill a signature line."*
- the signature lines read `______` and `Product Owner signature ______  Date ______`

**Evidence 3 — the matrix states the consequence itself.** Line 243: *"Until the Product Owner completes §8, V1.3.1
stays `REVISED — AWAITING PRODUCT OWNER APPROVAL`, `WPA-1` stays unauthorised, `Q-N` stays open …"*

**Evidence 4 — the document is not even registered as current.** `Select-String -Path
docs/governance/AMSDP_Docs_Index_V1.0.md -Pattern 'V1\.3\.1'` returns **Count = 0**. The last revision block in the
index is **Revision 171** (line 9185). An architecture the index does not register has not been adopted.

**Evidence 5 — no approval act is recorded anywhere.** `docs/decisions/` was listed in full: the newest decision record
is `AMSDP_Owner_Decisions_Baseline_10_December_2026_V1.0.md`, whose Part B §8 and §10 state expressly that the baseline
does **not** approve the architecture: *"It does **not**: approve Architecture V1.1 or a future V1.2 …"* / *"**Not
authorized:** Architecture V1.1 approval, WPA-1 execution, implementation, database changes, migrations, deployment, or
acceptance of implementation deliverables."*

**Verdict: `NOT PASSED`.** The missing act is a **Product Owner approval of a reconciled architecture**, recorded as a
signature/completion of the §8 block (or an equivalent dated approval record), and registration of that architecture in
the Docs Index. It is the Product Owner's act; no agent may perform or infer it.

### 3.2 `GATE-WPA1` — route inventory authorisation and completion: **NOT PASSED**

**What the gate requires** (Task List §4.1, line 136): *"the PO separately authorises the read-only route inventory,
after GATE-ARC"*. Task List §4.3 (lines 159–160): *"`GATE-WPA1` precedes any handler change, because an unscoped route
cannot be authorised by a route that has not been inventoried."* Task List §2.4 (lines 74–77) states `WPA-1` *"changes no
behaviour"* and *"**cannot begin** until the Product Owner approves the reconciled architecture **and** separately
authorises `WPA-1`."*

**Evidence 1 — the deliverable does not exist.** A recursive filename search over the whole workspace for
`inventory|route|WPA` returned **no** route-inventory document. A content search for `WPA-1 route inventory` and for
`route inventory` + capability/tenant source returned **0 results**. The `docs/` tree contains no WPA-1 deliverable of
any kind.

**Evidence 2 — the architecture keeps the gate closed.** V1.3.1, line 293 (item 5): *"**Nothing is approved and nothing
may start.** … `WPA-1` remains gated on that approval."*

**Verdict: `NOT PASSED`.** Two distinct things are missing, and they must not be conflated:

1. the **authorisation** for `WPA-1` — a Product Owner act, itself gated behind `GATE-ARC`; and
2. the **artefact** — the route inventory mapping every in-scope route to exactly one capability and one
   server-derived tenant source.

Acceptance criterion 1 of VS-01 (*"every in-scope route has exactly one capability and one server-derived tenant source;
routes missing either: zero"*) is **not measurable** until (2) exists, and (2) cannot legitimately be produced before
(1). This report therefore does **not** guess a matrix from the codebase: instruction §3.B makes the inventory the route
source of truth *"as the WPA-1 route inventory"*, and Task List §P4 says *"inventory supplied by GATE-WPA1, not
guessed."* Producing a substitute matrix here would manufacture the very artefact the gate withholds.

### 3.3 `GATE-TESTDB` — isolated test database: **NOT PASSED (partial)**

**What the gate requires** (Task List §4.1, line 138): *"a dedicated, least-privilege test database exists and is
approved, so destructive DB-backed tests never run against `amsdp`."*

**Verified — a candidate database exists (read-only read).** On the Ubuntu host, over the established SSH access
(`.clinerules` §13.3), with a read-only catalog query that reads no application rows:

```
docker compose exec -T db psql -U amsdp -d postgres -Atc 'select datname from pg_database order by 1'
→ amsdp · amsdp_ci_repro · amsdp_prepush_test · amsdp_seq4_test · amsdp_test · postgres · template0 · template1
```

**Verified — the least-privilege element is unmet.** The same read, returning database owners:

```
select datname, pg_get_userbyid(datdba) from pg_database order by 1
→ amsdp|amsdp · amsdp_ci_repro|amsdp · amsdp_prepush_test|amsdp · amsdp_seq4_test|amsdp · amsdp_test|amsdp
```

`amsdp_test` is owned by **`amsdp`** — the same role that owns the application database. A test database whose owner is
the application's owner role is **not** a least-privilege test target: that role can open the application database by
name. `.clinerules` §13.5 asks for *"a role scoped to the test database, never the application's owner role."*

**Verified — the fail-safe harness exists, so that part is not the gap.** `backend/common/test_safety.py` exists
(**23,512 bytes**) and implements the three-key confirmation (`AMSDP_TEST_MODE` / `AMSDP_TEST_TARGET` /
`AMSDP_TEST_CONFIRM`), the protected-database refusal, and the dedicated-test-database name contract
(`^amsdp[A-Za-z0-9_]*_test$`, also enforced in `_tools/amsdp_test_db_env.ps1`). `backend/conftest.py` enforces the same
at session start. **The guard is present; the missing element is the approved, least-privilege *database*, and a
recorded approval for it.**

**Verdict: `PARTIAL — NOT PASSED`.** Consequences for VS-01:

- The concurrency proof required by **acceptance criterion 8** is **`UNEXECUTED`**.
- Every denial-audit row read-back required by **criterion 2** is **`UNEXECUTED`**.
- No `BLOCKED — EVIDENCE REQUIRED` item may be reported as passing, and no DB-backed test may be run against `amsdp`,
  `amsdp_demo`, staging or production (instruction §2; `.clinerules` §13.5).

**Observed but not acted on.** Three further test databases exist on the host (`amsdp_ci_repro`, `amsdp_prepush_test`,
`amsdp_seq4_test`). Whether they are retained deliberately or are leftovers is **not decided here**. No database was
created, dropped, renamed, granted, migrated or read for rows by this task. Recorded for the Product Owner in §14.

### 3.4 `GATE-MIG` — migration approval: **NOT PASSED (nothing requested)**

No migration is proposed by this report, because no implementation decision was taken that would need one (§6).
Forward-only, idempotent migrations remain the only permitted form (`.clinerules` §3; Task List §P10), each under its own
approval. Planning note: the one schema question VS-01 names — global tenant-username uniqueness — turns out **not** to
need a migration; see §6.2.

### 3.5 `GATE-IMPL` — implementation authorisation: **RECEIVED**

Instruction `AMSDP-VS-01-IMPLEMENTATION-01` is the per-phase implementation authorisation required by Task List §4.1. It
names the phase (VS-01), its scope (instruction §3 A–F) and its exclusions (instruction §4). **It is received, and it
does not unlock the slice**, because instruction §2 makes `GATE-ARC` and `GATE-WPA1` conditions precedent — the
precedence `.clinerules` §1 places above any single task instruction.

### 3.6 `GATE-PROTECTED-FE` — protected frontend files: **NOT PASSED**

VS-01 §P11 (Task List lines 294–296) requires *"expiry→re-login recovery; an organisation context indicator; navigation
that mirrors server capabilities"* and states: *"Any edit to `AppShell.js` or `pages/login.js` needs
`GATE-PROTECTED-FE`."* This instruction neither grants that approval nor withdraws the requirement. In addition, six
frontend files are already carrying uncommitted work from another package (§13.2), which Task List §P12 and §5.4 item 4
treat as a sequencing constraint. **Not granted; not attempted.**

### 3.7 Summary of the stop boundary

Two gates are structurally blocking and cannot be worked around, reordered or deferred:

| Order | Blocking item | Owner of the act | What would unblock it |
|---|---|---|---|
| 1 | `GATE-ARC` | **Product Owner** | Approve the reconciled architecture: complete §8 of the V1.3.1 reconciliation matrix (or an equivalent dated approval record) and register the approved revision in the Docs Index. |
| 2 | `GATE-WPA1` | **Product Owner**, then agent | Authorise `WPA-1` after (1); the deliverable is the route inventory — one capability + one server-derived tenant source per in-scope route, with its measurement basis. |
| 3 | `GATE-TESTDB` | **Product Owner** (+ DBA act) | Approve (or create) a dedicated test database **owned by a least-privilege role**, and record the approval. |
| 4 | `GATE-PROTECTED-FE` | **Product Owner**, if `AppShell.js` / `pages/login.js` must change | Explicit approval for those named files. |

**At that boundary this task stops.** Implementation §3 A–F, tests §6 and increments §7 (WPA-2, WPA-3, WPA-4, WPA-5) are
all **not started**, and no dependent package was begun ahead of a prerequisite.

---

## 4. Existing-versus-missing assessment

Instruction §2 asks for *"a bounded existing-versus-missing assessment"* and forbids repeating the general codebase
analysis. This section therefore measures **presence only** — file existence and size, read from the working tree — and
deliberately makes **no** claim about behaviour. Behaviour classification is what `GATE-WPA1` exists to produce, and it
is what the missing route inventory would license.

### 4.1 Component presence, measured

| Component VS-01 would build on | File | Size | Classification |
|---|---|---|---|
| Capability definitions / permission mirror | `backend/common/permissions.py` | **12,944 B** | `EXISTS` — behaviour **not assessed** |
| Audit helper (append-only writes) | `backend/common/audit.py` | **3,082 B** | `EXISTS` — behaviour **not assessed** |
| Denial auditing | `backend/common/denial_audit.py` | **9,860 B** | `EXISTS` — behaviour **not assessed** |
| Token → principal → org/branch scope | `backend/common/auth.py` | **28,215 B** | `EXISTS` — behaviour **not assessed** |
| Three-key test fail-safe + protected-DB refusal | `backend/common/test_safety.py` | **23,512 B** | `EXISTS` — presence **VERIFIED** by this task (§3.3); not executed |
| Denial-audit tests | `backend/tests/test_denial_audit.py` | **9,072 B** | `EXISTS` — **not executed** |
| Cross-tenant / cross-branch isolation tests | `backend/tests/test_doctor_scope_isolation.py` | **28,531 B** | `EXISTS` — **not executed** |
| Fail-safe guard tests | `backend/tests/test_test_safety_guard.py` | **31,778 B** | `EXISTS` — **not executed** |
| Shared test support | `backend/tests/amsdp_test_support.py` | **21,528 B** | `EXISTS` — **not executed** |
| **Route → capability → tenant-source inventory** | — | — | **`MISSING`** — the `GATE-WPA1` deliverable |
| **Approved architecture (V1.3.1 or later)** | — | — | **`BLOCKED — EVIDENCE REQUIRED`** (§3.1) |

### 4.2 Mapping to the instruction's classification vocabulary

The instruction (§2) requires every VS-01 component to be classified as `EXISTS — VERIFIED`, `PARTIAL — EXTENDED`,
`EXISTS BUT DISCONNECTED — WIRED`, `MISSING — IMPLEMENTED`, `DEFERRED — JUSTIFIED` or `BLOCKED — EVIDENCE REQUIRED`.
Because the gate check stopped the task before any component was analysed in depth, **almost every row is
`BLOCKED — EVIDENCE REQUIRED`, and that is the honest classification**:

| VS-01 acceptance criterion | Classification | Why |
|---|---|---|
| 1 — every in-scope route: one capability, one server-derived tenant source, zero gaps | **`BLOCKED — EVIDENCE REQUIRED`** | The route inventory that defines "in-scope" and "the source" does not exist (§3.2). The criterion is not measurable. |
| 2 — denials recorded and written, never swallowed | **`BLOCKED — EVIDENCE REQUIRED`** | The write-and-read-back proof needs a DB-backed test → `GATE-TESTDB` unpassed (§3.3). |
| 3 — tenant context derived from the token, never from the body | **`BLOCKED — EVIDENCE REQUIRED`** | Requires the route inventory to know which routes currently read a body-supplied org/branch. |
| 4 — cross-tenant / cross-branch fails closed with **404** | **`BLOCKED — EVIDENCE REQUIRED`** | Same; and any behavioural change is a handler edit, which `GATE-WPA1` gates. |
| 5 — principal's org/branch never trusted from the client | **`BLOCKED — EVIDENCE REQUIRED`** | As above. |
| 6 — session/organisation switching authority | **`BLOCKED — EVIDENCE REQUIRED`** | Requires an approved architecture (§3.1) — the switching model is an architecture decision. |
| 7 — platform (`AMSDP Admin`) vs tenant separation at the DB level | **`BLOCKED — EVIDENCE REQUIRED`** | A DB-level separation is a schema decision, i.e. `GATE-MIG` (§3.4) plus an approved design. |
| 8 — global tenant-username uniqueness **at the database constraint level** | **`EXISTS — VERIFIED`** for the constraint; the concurrency proof is `BLOCKED — EVIDENCE REQUIRED` | See §6.2 — read-only catalog inspection shows a global `UNIQUE` constraint already exists. Only the concurrent-INSERT proof is unavailable. |
| 9 — protected routes refuse a token whose principal is gone/disabled | **`BLOCKED — EVIDENCE REQUIRED`** | Handler behaviour; gated by the inventory. |
| 10 — the matrix is the evidence, gaps closed by explicit wiring | **`BLOCKED — EVIDENCE REQUIRED`** | The matrix does not exist; it is the `GATE-WPA1` deliverable. |

**No component was reclassified from `BLOCKED` to `IMPLEMENTED` or `VERIFIED` by this task**, and none may be until the
prerequisites exist.

---

## 5. Files added, modified and deleted

### 5.1 Added

| Path | Type | Purpose |
|---|---|---|
| `docs/implementation/AMSDP_VS-01_IMPLEMENTATION_REPORT_V1.0.md` | **this report** | The required blocked-state record. Written under `.clinerules` §11 (single authoritative docs tree; subject folder `implementation/`). |

**Destination collision check (`.clinerules` §11):** the target path was verified **ABSENT** before writing. No existing
document was overwritten, moved, renamed or deleted.

### 5.2 Modified

| Path | Change | Classification |
|---|---|---|
| `docs/governance/AMSDP_Docs_Index_V1.0.md` | One additive revision block registering this report, following the file's existing revision convention. | Required by `.clinerules` §12 (*"Creating … a document obligates an index update in the same task"*). **Additive only** — no existing row, table or revision was altered or removed. |

### 5.3 Deleted

**None.** No file, row, branch, container, volume or database object was deleted by this task.

### 5.4 Application code — explicitly untouched

No file under `backend/`, `frontend/`, `_tools/`, `alembic/` or `ai_factory/` was created, modified, moved or deleted.
The `git status --porcelain` output in §16 is the proof: the only new entry attributable to this task is this report,
and the only modified tracked file is the Docs Index.

---

## 6. Database migrations and schema changes

**Migrations created: 0. Migrations applied: 0. Schema changes: 0. Alembic revision before and after: unchanged.**

### 6.1 Why nothing was migrated

No implementation decision was taken that requires a schema change: the slice did not start (§3.7). The only schema
question VS-01 names is answered below from the existing database, read-only, with **no** DDL of any kind.

### 6.2 The one schema fact VS-01 asks about — global tenant-username uniqueness

Instruction §3.F requires *"Verify global tenant-username uniqueness at the database constraint level. If the required
constraint is absent, identify the exact migration required."*

**Read-only catalog inspection** on the Ubuntu host — `docker compose exec -T db psql -U amsdp -d amsdp -c '\d staff_users'`
— reports, for the `username` column, `character varying(100) NOT NULL`, and under `Indexes`:

```
"staff_users_username_key" UNIQUE CONSTRAINT, btree (username)
```

**Finding: the constraint exists and is global.** The unique index is on `username` **alone**, not on
`(organization_id, username)`. Usernames are therefore already unique across *all* organisations at the database level,
which is exactly what "global tenant-username uniqueness at the database constraint level" requires.

**Consequence — a good one for the slice:** criterion 8's **constraint** requirement is already satisfied by the schema,
so **no migration is needed for it**, and `GATE-MIG` is not required for this item. What remains for criterion 8 is the
**concurrency proof** (two simultaneous inserts of the same username in different tenants, one rejected with the
constraint's error mapped to a clear API response). That proof is a DB-backed test and is **`UNEXECUTED`** because
`GATE-TESTDB` is unpassed (§3.3).

**Scope of this finding — stated precisely so it is not over-read:**

- It is a **read of the development database `amsdp`'s catalog only** (`pg_indexes` / `\d` metadata). No row was read,
  written, updated or deleted; no test ran.
- It says nothing about whether `amsdp_test`, staging or any other environment has the same constraint; only that the
  database of record does.
- It does **not** verify the *behaviour* around the constraint (error mapping, refusal code, audit of the denial). Those
  remain `BLOCKED — EVIDENCE REQUIRED`.
- `staff_users` carries the tenant column, so a `username`-only unique constraint is genuinely cross-tenant. That the
  table **is** the tenant-scoped principal table was confirmed only by the presence of the constraint definition; no
  column-by-column review was performed.

---

## 7. Implementation not performed — area by area

Instruction §3 defines six work areas (A–F). **None was started.** Each is stated below with its reason and its blocking
gate, so the gap is unambiguous.

| Area | Instruction | Status | Reason |
|---|---|---|---|
| **Route → capability → tenant-source matrix** (criterion 1) | §3.B, §3.C | **NOT PRODUCED** | The matrix *is* the `GATE-WPA1` deliverable. Substituting one would invent the artefact the gate withholds (§3.2). |
| **Tenant context from token, never from body** | §3.A, §3.C | **NOT IMPLEMENTED** | A handler change; `GATE-WPA1` precedes any handler change (Task List §4.3). |
| **Authorization enforcement + 404 fail-closed** | §3.D | **NOT IMPLEMENTED** | Same; plus criterion 4's proof needs DB-backed tests (`GATE-TESTDB`). |
| **Denial audit writes and read-back** | §3.E | **NOT IMPLEMENTED** | `common/denial_audit.py` exists (9,860 B) but was **not modified**; verification requires a DB-backed test (`GATE-TESTDB`). |
| **Session / organisation switching** | §3.A | **NOT IMPLEMENTED** | The switching model is an architecture decision and only V1.3.1 proposes it — unapproved (§3.1). |
| **Platform (`AMSDP Admin`) vs tenant separation** | §3 | **NOT IMPLEMENTED** | DB-level separation = schema decision (`GATE-MIG`) on an unapproved design. The names `ROLE_AMSDP_ADMIN`, `amsdp_admin` and `AMSDP Admin` were **not** introduced. |
| **Protected frontend** (`AppShell.js`, `pages/login.js`) | §3.P11 | **NOT TOUCHED** | `GATE-PROTECTED-FE` not granted (§3.6). |

**No route-capability matrix was produced in any form** — not as a document, not as a table in this report, not as a
partially-filled draft. That is deliberate and is the substance of `GATE-WPA1`.

---

## 8. Tests — what was executed and what was not

### 8.1 Executed: zero VS-01 tests; zero suites

| Item | Result |
|---|---|
| VS-01 security tests written | **0** |
| VS-01 security tests executed | **0** |
| `pytest` / `npm test` / `next build` run by this task | **not run** |
| Tests passing | **none claimed** |
| Tests failing | **none claimed** |

No suite was run because **no code changed**. Running the backend suite has no evidential value for VS-01, and the
destructive DB-backed modules are forbidden against `amsdp` (`.clinerules` §13.5). Per `.clinerules` §9 the agent does
not execute test suites unless the task requires it; this task's required evidence is gate status, which was gathered by
read-only inspection.

### 8.2 Required by VS-01 but `UNEXECUTED` / `BLOCKED`

| # | Test the instruction requires (§6) | Status | Blocking gate |
|---|---|---|---|
| 1 | Matrix completeness: every in-scope route has one capability and one server-derived tenant source; zero gaps | **`UNEXECUTED`** | `GATE-WPA1` — nothing to measure against |
| 2 | Denial is persisted: attempt a denial, then read the audit row back | **`UNEXECUTED`** | `GATE-TESTDB` |
| 3 | Body-supplied org/branch is ignored (token wins) | **`UNEXECUTED`** | `GATE-WPA1` + `GATE-TESTDB` |
| 4 | Cross-tenant read → **404**, not 403; cross-branch likewise | **`UNEXECUTED`** | `GATE-WPA1` + `GATE-TESTDB` |
| 5 | Disabled/deleted principal's token is refused by protected routes | **`UNEXECUTED`** | `GATE-WPA1` + `GATE-TESTDB` |
| 6 | Organisation switching refuses an unpermitted target | **`UNEXECUTED`** | `GATE-ARC` (model unapproved) |
| 7 | Platform/tenant separation: an `AMSDP Admin` cannot read tenant business rows | **`UNEXECUTED`** | `GATE-ARC` + `GATE-MIG` |
| 8 | Concurrent duplicate username across tenants → one rejected, mapped cleanly | **`UNEXECUTED`** (constraint itself verified, §6.2) | `GATE-TESTDB` |
| 9 | Negative control: a deliberately unguarded route must **fail** the matrix check | **`UNEXECUTED`** | `GATE-WPA1` |
| 10 | Every VS-01 gap closed by explicit wiring, not by UI disabling | **`UNEXECUTED`** | `GATE-WPA1` |

**Instruction §6's rule is honoured:** items marked `BLOCKED — EVIDENCE REQUIRED` are **not** reported as passing, and
the negative control was not skipped in a way that would let a green suite be mistaken for proof of protection.

---

## 9. Documents read and cited

Every claim in §3 is anchored to a file opened in this session (`.clinerules` §12: *"Cite the path you actually opened"*).

| Document | Path | Read for |
|---|---|---|
| Numbered Vertical Slice Task List V1.0 | `docs/plan/AMSDP_Numbered_Vertical_Slice_Task_List_V1.0.md` | §2.4 WPA-1 scope, §4.1 gate definitions, §4.3 ordering, §5.4 sequencing, §6 VS-01 P1–P12 and criteria 1–10, §11.2 stop rules |
| Owner Decisions Baseline 10 Dec 2026 V1.0 | `docs/decisions/AMSDP_Owner_Decisions_Baseline_10_December_2026_V1.0.md` | Part B §8/§10 — what the baseline explicitly does **not** authorise |
| Architecture V1.3.1 | `docs/architecture/AMSDP_RBAC_Multi_Tenancy_and_Self_Service_Onboarding_Architecture_V1.3.1.md` | Header status lines (§3.1 evidence 1); line 293 item 5 |
| V1.3.1 PO Review Reconciliation Matrix | `docs/architecture/AMSDP_Architecture_V1.3.1_PO_Review_Reconciliation_Matrix_V1.0.md` | §8 acceptance block (lines 203–234); line 243 consequence |
| V1.3.1 Completion Report | `docs/architecture/AMSDP_Architecture_V1.3.1_Completion_Report.md` | What V1.3.1 claims to have changed |
| V1.3 → V1.3.1 Change Log | `docs/architecture/AMSDP_Architecture_V1.3_to_V1.3.1_Change_Log.md` | The revision boundary |
| Docs Index V1.0 | `docs/governance/AMSDP_Docs_Index_V1.0.md` | Registration state of V1.3.1 (0 hits); revision convention used for this report's registration |
| Work Package Execution Register V1.0 | `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` | Approval `A-3` (test-DB harness) discharge; host SHA history |
| PO recovery reports | `docs/po-recovery/` | Host state and prior gate readings |

**Not read, and why that is correct:** no document was created, no architecture revision was produced (instruction §2:
*"Do not create another architecture version"*), and no implementation analysis of route handlers, permissions or
sessions was performed (§2: *"Do not repeat the general codebase analysis"*).

---

## 10. Environment, deployment and data actions

| Category | Actions taken |
|---|---|
| Git: stage / commit / push / merge / revert | **none** — 0 commits; `git ls-remote` still reports `4e1efe1…` |
| Deployment to the Ubuntu host (`.clinerules` §15) | **none** — no fetch, no rebuild, no `docker compose up`, no restart |
| Containers / volumes / networks | **none touched**; no `down`, no `-v`, no prune |
| Alembic migrations / DDL | **none** |
| Database writes, seeds, resets, restores | **none** |
| Database ownership / role / credential changes | **none** |
| Read-only DB access | **catalog only** — `pg_database` (names + owners) and `\d staff_users` (constraint metadata); **no application row read** |
| `.env` / credentials / secrets | **not read, not printed, not copied, not committed** |
| Protected frontend files | **not touched** (§13) |
| Other packages' uncommitted work | **preserved byte-for-byte** (§13.2) |

**No environment variable, token, DSN or password appears anywhere in this report** (`.clinerules` §3, §12).

---

## 11. Command evidence log

All commands were read-only. Nothing in this log changes state.

### 11.1 Repository and publication state (Windows workstation)

| Command | Result |
|---|---|
| `git rev-parse --abbrev-ref HEAD` | `hackathon-mvp` |
| `git rev-parse HEAD` | `4e1efe16bdb1df350d9a4b34d9f8ab0ac487727a` |
| `git ls-remote origin hackathon-mvp` | `4e1efe16bdb1df350d9a4b34d9f8ab0ac487727a` → **HEAD is published; tree is in sync** |
| `git status --porcelain=v1` (counted) | 32 entries — 6 modified, 26 untracked (§13.2) |
| `git diff --stat` | 6 files changed, +160 / −53 |
| `git rev-list --count 90a081fb…HEAD` | `7` — the Ubuntu host is 7 commits behind the published branch |

### 11.2 Document, deliverable and file-presence checks

| Check | Result |
|---|---|
| VS-01 report destination `docs/implementation/AMSDP_VS-01_IMPLEMENTATION_REPORT_V1.0.md` | **ABSENT** — collision check passed before writing |
| Filename search `inventory|route|WPA` across the workspace | **no** route-inventory deliverable |
| Content search `WPA-1 route inventory`; `route inventory` + capability/tenant source | **0 results** |
| `Select-String 'V1\.3\.1' docs/governance/AMSDP_Docs_Index_V1.0.md` | **Count = 0** — the architecture is not registered |
| Last revision block in the Docs Index | **Revision 171** (line 9185) |
| `Get-ChildItem` on the nine `backend/common` / `backend/tests` files | all present; sizes recorded in §4.1 |

### 11.3 Ubuntu host reads (`.clinerules` §13.3 / §13.4 — discover, never assume)

| Read | Result |
|---|---|
| SSH reachability | `ssh -o BatchMode=yes … shomonrobie@192.168.68.108` → succeeds, no interactive prompt |
| Host identity / repository | `shomonrobie-H81M-DS2`; `~/amsdp` on `hackathon-mvp` at `90a081fb171e0d5bf826dc6b1bf767b2506e1b1d` |
| `select datname from pg_database order by 1` | `amsdp`, `amsdp_ci_repro`, `amsdp_prepush_test`, `amsdp_seq4_test`, `amsdp_test`, `postgres`, `template0`, `template1` |
| `select datname, pg_get_userbyid(datdba) …` | every database owned by role `amsdp` |
| `\d staff_users` | `username varchar(100) NOT NULL`; `"staff_users_username_key" UNIQUE CONSTRAINT, btree (username)` |
| `alembic_version` | **not queried** — no migration was deployed, so no revision comparison was required |

### 11.4 What this log deliberately does not show

No `pytest`, no `npm`, no `next build`, no `docker compose build|up|restart`, no `alembic`, no `pg_dump`, no `git`
write command, and no `psql` statement that reads or writes an application row. Those are recorded as **not run** in §8
and §10 rather than implied.

---

## 12. Verification method and its limits (`.clinerules` §7)

**What was verified, and to what level.**

| Claim | Level | Independent artefact |
|---|---|---|
| `GATE-ARC` unpassed | **VERIFIED** | The architecture's own status line + the blank §8 signature block + the Docs Index 0-hit — three independent artefacts, not one |
| `GATE-WPA1` unpassed | **VERIFIED** | Filename search **and** content search both empty, plus the architecture's own statement that `WPA-1` is gated |
| `amsdp_test` exists | **VERIFIED** | Live read-only catalog query on the host |
| `amsdp_test` is not least-privilege | **VERIFIED** | The same query's owner column |
| Global username uniqueness exists | **VERIFIED** — at constraint level | `\d staff_users` on the live database |
| The fail-safe harness exists | **IMPLEMENTED** (presence measured only) | File present, 23,512 B — **not executed**, so not TESTED |
| Anything about VS-01 behaviour | **nothing claimed** | — |

**Limits stated plainly.**

- No browser run, no API call, no row-level DB read, no test execution — therefore **nothing in VS-01 is VERIFIED**.
- The gate findings are documentary and structural, and do not depend on runtime behaviour; that is why they are
  decisive without a test run.
- The single runtime read (`\d staff_users`) proves a constraint exists in **one** environment only.

---

## 13. Protected and other-package files preserved

### 13.1 Protected frontend files

Task List §P12 designates `frontend/components/AppShell.js` and `frontend/pages/login.js` as protected. **Neither was
touched by this task** — no edit, no staging, no revert. `pages/login.js` remains **untracked** exactly as found (§13.2).
Awaiting `GATE-PROTECTED-FE` if VS-01 §P11 is ever to be satisfied (§3.6).

### 13.2 Uncommitted work belonging to other packages — preserved byte-for-byte

`git status --porcelain=v1` at the **start** of this task reported 32 entries: **6 modified, 26 untracked**. All of it
belongs to other work (the public-website package and the architecture V1.2/V1.3/V1.3.1 documentation chain). None was
reverted, stashed, cleaned, staged, committed, moved, renamed, formatted or edited. `.clinerules` §9 and §14.2 forbid
exactly that kind of tidying, and §14.3 withholds authority for it.

**Modified (6)** — carried other-package work, plus this task's one additive index row:

| File | Pre-existing change | This task |
|---|---|---|
| `docs/governance/AMSDP_Docs_Index_V1.0.md` | **+139 lines** of prior registration work, in the tree before this task started | Added one further additive registration block (§5.2). No pre-existing line altered or removed. |
| `frontend/components/AppShell.js` | 18 lines changed (public-website package) | **untouched** |
| `frontend/components/ui/Alert.js` | 2 lines changed | **untouched** |
| `frontend/lib/auth.js` | 2 lines changed | **untouched** |
| `frontend/pages/_app.js` | 1 line changed | **untouched** |
| `frontend/pages/index.js` | 51 lines changed | **untouched** |

**Untracked (26 at start; 27 now, the new entry being this report):**

`docs/architecture/` — `AMSDP_Architecture_V1.1_to_V1.2_Change_Log.md`,
`AMSDP_Architecture_V1.2_Completion_Report_V1.0.md`,
`AMSDP_Architecture_V1.2_PO_Decision_and_Review_Reconciliation_Matrix_V1.0.md`,
`AMSDP_Architecture_V1.2_to_V1.3_Change_Log.md`, `AMSDP_Architecture_V1.3.1_Completion_Report_V1.0.md`,
`AMSDP_Architecture_V1.3.1_PO_Review_Reconciliation_Matrix_V1.0.md`,
`AMSDP_Architecture_V1.3_Completion_Report_V1.0.md`,
`AMSDP_Architecture_V1.3_PO_Decision_and_Review_Reconciliation_Matrix_V1.0.md`,
`AMSDP_Architecture_V1.3_to_V1.3.1_Change_Log.md`,
`AMSDP_RBAC_Multi_Tenancy_and_Self_Service_Onboarding_Architecture_V1.2.md`,
`…_V1.3.1.md`, `…_V1.3.md` (12 files) ·
`docs/audit/AMSDP_Master_Programme_Reconciliation_Audit_V1.0.md` ·
`docs/chatgpt/AMSDP-Cline-Implementation-Roadmap-PREPARATION-ONLY.md` ·
`docs/decisions/AMSDP_Owner_Decisions_Baseline_10_December_2026_V1.0.md` ·
`docs/governance/AMSDP-PO-BASELINE-2026-12-10.md` ·
`docs/implementation/AMSDP_PUBLIC_WEBSITE_IMPLEMENTATION_REPORT.md` ·
`docs/plan/AMSDP_Numbered_Vertical_Slice_Task_List_V1.0.md` ·
`docs/plan/AMSDP_Remaining_Work_Implementation_Plan_V1.0.md` ·
`docs/po-recovery/` · `frontend/components/public/` · `frontend/lib/public/` · `frontend/pages/login.js` ·
`frontend/pages/public/` · `frontend/styles/public.css` · `frontend/tests/public-site.test.mjs`.

**This task adds exactly one untracked entry** — `docs/implementation/AMSDP_VS-01_IMPLEMENTATION_REPORT_V1.0.md`.

---

## 14. Known gaps, deferred items and observations for the Product Owner

### 14.1 Gaps created by the gates (must be closed before VS-01 can run)

| ID | Gap | Owner | Consequence if unresolved |
|---|---|---|---|
| **G-1** | Architecture approval unrecorded — §8 of the V1.3.1 reconciliation matrix is blank, and the Docs Index does not register V1.3.1 | **Product Owner** | `GATE-ARC` stays unpassed; VS-01 and every dependent slice stay blocked |
| **G-2** | No route inventory exists | **Product Owner** authorises `WPA-1` → agent produces it | Criterion 1 is unmeasurable; no handler may be changed |
| **G-3** | `amsdp_test` exists but is owned by the application's owner role, and no approval is recorded | **Product Owner** (+ DBA act) | All DB-backed proof for criteria 2, 4, 5, 8, 9 stays `UNEXECUTED` |
| **G-4** | `GATE-PROTECTED-FE` not granted | **Product Owner**, if frontend work is required | VS-01 §P11 cannot be delivered |

### 14.2 Deferred, with justification

| Item | Why deferred |
|---|---|
| `WPA-2`…`WPA-5` (VS-01 §7 increments) | Dependent on `WPA-1`; Task List §P5–P7 forbid beginning a dependent package early |
| Any relocation/absorption of `frontend/pages/login.js` or organisation-switching UI | Architecture decision, unapproved (`GATE-ARC`) |
| Membership-dependency check on the role hierarchy | Task List places it with VS-04 / `WPA-4`; not VS-01's to decide |

### 14.3 Observations that need a Product Owner answer (not defects this task may fix)

| ID | Observation | Question for the Product Owner |
|---|---|---|
| **O-1** | Four test-oriented databases exist on the host (`amsdp_test`, `amsdp_ci_repro`, `amsdp_prepush_test`, `amsdp_seq4_test`), all owned by `amsdp` | Which, if any, is the **approved** VS-01 test target, and should a least-privilege role be created for it? |
| **O-2** | Architecture V1.3.1 is not registered in `docs/governance/AMSDP_Docs_Index_V1.0.md` (0 hits) | Should registration follow approval, or is the index expected to list pending revisions too? |
| **O-3** | The Task List cites **`POB-07`** as the basis for the `AMSDP Admin` role name, while the baseline's `POB-07` is the Doctor Assistant role; the platform-administrator row appears to be **`POB-20`** | Confirm the intended citation before VS-01 introduces any role name |
| **O-4** | `.clinerules` §15 authorises routine deployment, but the host sits **7 commits behind** published `hackathon-mvp` | Deployment is out of scope here; flagged only so the drift is not mistaken for a VS-01 failure |

**No observation above was acted on.** Each is recorded because `.clinerules` §1 requires a conflict or ambiguity to be
reported rather than silently resolved.

---

## 15. Rollback

**There is nothing functional to roll back.** No code, schema, container, configuration or database object changed.

To withdraw this task's documentary footprint entirely:

1. **Delete** `docs/implementation/AMSDP_VS-01_IMPLEMENTATION_REPORT_V1.0.md`.
2. **Remove** the two additive pieces this report adds to `docs/governance/AMSDP_Docs_Index_V1.0.md`: the single
   `implementation/`-table row and the self-contained Revision 172 block. Both are appended at the end of their
   respective sections, so removing them restores the index to its pre-task content; **no pre-existing line was altered
   or deleted** (verified: the file's diff is +68 insertions / 0 deletions attributable to this task).
3. **No** `git revert` is needed while the changes are uncommitted. If they are later committed and must be undone,
   `git revert <sha>` — **never** `reset --hard`, `clean`, `stash` or `checkout .` (`.clinerules` §9, §14.2).

**Deliberately not part of rollback:** no database restore, no volume operation, no deployment reversal, no frontend
revert. None of those was performed, so none needs undoing, and none may be bundled into an automatic rollback
(`.clinerules` §15.4 F).

---

## 16. Final Git state

Measured before the Docs Index registration was applied. After that registration the same index file's diff reads
**+207 insertions / 0 deletions**, of which **+68 are this task's** (one table row + the Revision 172 block); the
pre-existing +139 predate this task. Nothing is deleted anywhere, so the change is verifiable as purely additive.

```
$ git status --porcelain=v1
 M docs/governance/AMSDP_Docs_Index_V1.0.md
 M frontend/components/AppShell.js
 M frontend/components/ui/Alert.js
 M frontend/lib/auth.js
 M frontend/pages/_app.js
 M frontend/pages/index.js
?? docs/architecture/AMSDP_Architecture_V1.1_to_V1.2_Change_Log.md
?? docs/architecture/AMSDP_Architecture_V1.2_Completion_Report_V1.0.md
?? docs/architecture/AMSDP_Architecture_V1.2_PO_Decision_and_Review_Reconciliation_Matrix_V1.0.md
?? docs/architecture/AMSDP_Architecture_V1.2_to_V1.3_Change_Log.md
?? docs/architecture/AMSDP_Architecture_V1.3.1_Completion_Report_V1.0.md
?? docs/architecture/AMSDP_Architecture_V1.3.1_PO_Review_Reconciliation_Matrix_V1.0.md
?? docs/architecture/AMSDP_Architecture_V1.3_Completion_Report_V1.0.md
?? docs/architecture/AMSDP_Architecture_V1.3_PO_Decision_and_Review_Reconciliation_Matrix_V1.0.md
?? docs/architecture/AMSDP_Architecture_V1.3_to_V1.3.1_Change_Log.md
?? docs/architecture/AMSDP_RBAC_Multi_Tenancy_and_Self_Service_Onboarding_Architecture_V1.2.md
?? docs/architecture/AMSDP_RBAC_Multi_Tenancy_and_Self_Service_Onboarding_Architecture_V1.3.1.md
?? docs/architecture/AMSDP_RBAC_Multi_Tenancy_and_Self_Service_Onboarding_Architecture_V1.3.md
?? docs/audit/AMSDP_Master_Programme_Reconciliation_Audit_V1.0.md
?? docs/chatgpt/AMSDP-Cline-Implementation-Roadmap-PREPARATION-ONLY.md
?? docs/decisions/AMSDP_Owner_Decisions_Baseline_10_December_2026_V1.0.md
?? docs/governance/AMSDP-PO-BASELINE-2026-12-10.md
?? docs/implementation/AMSDP_PUBLIC_WEBSITE_IMPLEMENTATION_REPORT.md
?? docs/implementation/AMSDP_VS-01_IMPLEMENTATION_REPORT_V1.0.md     ← added by this task
?? docs/plan/AMSDP_Numbered_Vertical_Slice_Task_List_V1.0.md
?? docs/plan/AMSDP_Remaining_Work_Implementation_Plan_V1.0.md
?? docs/po-recovery/
?? frontend/components/public/
?? frontend/lib/public/
?? frontend/pages/login.js
?? frontend/pages/public/
?? frontend/styles/public.css
?? frontend/tests/public-site.test.mjs

$ git diff --stat
 docs/governance/AMSDP_Docs_Index_V1.0.md | 139 +++++++++++++++++++++++++++++++
 frontend/components/AppShell.js          |  18 ++--
 frontend/components/ui/Alert.js          |   2 +-
 frontend/lib/auth.js                     |   2 +-
 frontend/pages/_app.js                   |   1 +
 frontend/pages/index.js                  |  51 ++----------
 6 files changed, 160 insertions(+), 53 deletions(-)
```

### 16.1 HEAD

`4e1efe16bdb1df350d9a4b34d9f8ab0ac487727a` — **identical to the starting commit.** No commit, tag, branch or remote ref
was created or modified by this task.

### 16.2 Exactly what this task contributes to that tree

| Path | Status | Nature |
|---|---|---|
| `docs/implementation/AMSDP_VS-01_IMPLEMENTATION_REPORT_V1.0.md` | new, untracked | This report |
| `docs/governance/AMSDP_Docs_Index_V1.0.md` | modified | **Additive**: one row appended to the live `implementation/` table and one Revision 172 block appended after Revision 171. The file's pre-existing +139 diff lines that appear above predate this task (§13.2); this task's own contribution is +68 lines, 0 deletions |

Everything else in the listing is another package's work and is unchanged by this task (§13.2).

---

## 17. This is not Product Owner acceptance

**This report is not an approval, an authorisation, a sign-off or an acceptance of anything.** It asserts no capability
and grants no permission.

- It **cannot** pass `GATE-ARC` or `GATE-WPA1`; only the Product Owner can (`docs/plan/AMSDP_Numbered_Vertical_Slice_Task_List_V1.0.md` §4).
- It does **not** approve the architecture, authorise `WPA-1`, approve a test database, approve a migration, or approve
  a change to a protected frontend file.
- It does **not** accept any implementation deliverable, and it does **not** claim that VS-01 has started.
- The blank Product Owner acceptance block in
  `docs/architecture/AMSDP_Architecture_V1.3.1_PO_Review_Reconciliation_Matrix_V1.0.md` §8 **remains blank** — this task
  did not fill, alter or approach it (`.clinerules` §3; the matrix's own instruction that *"an agent must not fill a
  signature line"*).

**What the Product Owner is asked for** is exactly the four acts in §3.7 — nothing more, and nothing bundled.

---

## 18. Governance and Skill Compliance (`.clinerules` §6)

### 18.1 Applicable governance documents and skills selected

| Domain (`.clinerules` §4 row) | Governance applied | Skill |
|---|---|---|
| Authentication, login, sessions, RBAC, permissions | `saas-auth-and-authorisation.md` (as adapted, Assessment §3); Business Rules §7–8; `backend/common/permissions.py` | **none installed** |
| Multi-tenant data, org/branch isolation | `saas-multitenant-data.md` (as adapted); Business Rules §4–6; `backend/common/auth.py` scope checks | **none installed** |
| Backend API / service endpoints | `saas-application-security.md` (as adapted); Business Rules Parts II–X | **none installed** |
| Audit / data integrity | `saas-observability.md` (as adapted); `backend/common/audit.py`; Business Rules Part X | **none installed** |
| Documentation: reading, writing, placement | `.clinerules` §11–§12; `docs/governance/AMSDP_Docs_Index_V1.0.md`; `docs/governance/AMSDP_Docs_Inventory_and_Migration_Manifest_V1.0.md` | **none installed** |
| Source-state verification (repo, host) | `.clinerules` §7, §13, §14, §15 | **none installed** |

**Skills: NONE installed and NONE used.** Verified in `.clinerules` §5: no `.clinerules/skills/`, no `.claude/skills/`, no
repository `skills/` directory. **No skill was claimed.** None was invented, and no skill material beyond the project's own
governance documents was consulted.

### 18.2 Evidence that the instructions were followed

| Instruction | How it was obeyed |
|---|---|
| `.clinerules` §1 precedence | Owner documents and the Task List's gate ordering were followed **above** the task instruction's own scope grant (§3.5) |
| §2 automatic routing steps 1–7 | Domains parsed; `docs/governance/AMSDP_Docs_Index_V1.0.md` read first; governing documents loaded; conflicts checked; **no code written** because a gate failed |
| §3 non-negotiables | No secret logged or exposed (§10); access never inferred from a request body (no service touched at all); no `organization_id` second-tenant column introduced; audit trail neither deleted nor rewritten; denials **not silently swallowed** — this report *is* the recorded denial of authorisation; no ad-hoc schema act; **no capability claimed that is not verified** (§12) |
| §7 evidence standard | Every claim is tagged `IMPLEMENTED` / `TESTED` / `VERIFIED` / `ACCEPTED`; nothing is claimed beyond its level; §12 lists what is unverified |
| §9 execution boundaries | No suite executed, no server started; no destructive Git command; other packages' work preserved (§13.2) |
| §11 documentation output location | Report written under `docs/implementation/` — the subject folder for an implementation report; collision checked first; **nothing overwritten, moved or deleted** |
| §12 documentation reading | Index read first; documents cited by the path opened in this session (§9); large documents read in targeted ranges only |
| §13 development environment | Host and database discovered by read-only commands, never assumed (§11.3); the Windows-local address was **not** used to judge the database; no database created, migrated, seeded or dropped |
| §5 of this task (reporting constraints) | No implementation claimed; no migration claimed; no test claimed; no route matrix produced; no protected file touched; gates reported with the exact missing artefact |

### 18.3 Tests and verification performed — real results only

| Item | Real result |
|---|---|
| VS-01 tests written / executed | **0 / 0** |
| Test suites executed by this task | **0** |
| Gate verification | **6 gates read; 4 not passed, 1 received, 1 partial** (§3) |
| Runtime reads | 3 — `pg_database` names, `pg_database` owners, `\d staff_users` (§11.3) |
| Files changed | 1 created (this report), 1 modified additively (Docs Index) |

### 18.4 Deviations, exceptions and unresolved issues

1. **Deviation (recorded, not silent): read-only access to the host database.** Instruction §2's stop rule was applied to
   *implementation*; three catalog-level reads were nonetheless made because `.clinerules` §13.4 requires names, ports and
   revisions to be **discovered rather than assumed**, and §3.3/§6.2 required the test-database and constraint facts to be
   *measured*. **No application row was read or written and no DDL was executed.** If the Product Owner considers even
   catalog reads to be outside the stop boundary, the affected claims are §3.3, §6.2 and §12 — all labelled accordingly.
2. **Exception: `.clinerules` §9 "no test suites unless requested" was honoured by running none** — so the pre-existing
   `backend/tests/` modules referenced in §4.1 remain unexecuted by this task and nothing about them is claimed.
3. **Unresolved: `GATE-ARC`, `GATE-WPA1`, `GATE-TESTDB`, `GATE-PROTECTED-FE`** — §3 and §14.1.
4. **Unresolved: O-1…O-4** — §14.3, each awaiting a Product Owner answer.
5. **Document defect noted, not fixed:** the Task List's `POB-07` citation for the `AMSDP Admin` role name (O-3). Fixing it
   would be editing a document that is part of another in-flight package, and it is not this task's authority.
6. **Skills unavailable:** none installed; §18.1. No substitute was simulated.

### 18.5 Where this report was written, and the index obligation

- **Written to:** `docs/implementation/AMSDP_VS-01_IMPLEMENTATION_REPORT_V1.0.md` — chosen by `.clinerules` §11 (subject
  subfolder `implementation/`), not by asking.
- **No migration was involved**, so no manifest entry is required (§11).
- **Index obligation discharged in the same task:** registered in `docs/governance/AMSDP_Docs_Index_V1.0.md` as
  **Revision 172** plus one row in the live `implementation/` table (§12 — *an unindexed document is an incomplete task*).

---

**End of report. Status: `BLOCKED`. Implementation not started. Nothing tested. Nothing verified. Not accepted.**

---

## Addendum A — Standing delegation preflight (2026-12-11)

**Authority:** `AMSDP-AI-DELEGATION-LOOP-001`, the Product Owner's standing delegation of 2026-12-11. This addendum records
the mandatory §3 preflight and the gate ledger at the moment the standing delegation arrived. It **reopens nothing** in
§1–§18 above and supersedes no verdict: it updates four facts that have changed since this report was written, re-measures
the rest, and stops where the gates stop.

**Status of this addendum:** `PREFLIGHT COMPLETE — VS-01 STILL BLOCKED`. No code, test, migration, database, seed,
business-data or deployment act was performed. Nothing is staged; `HEAD` is unchanged.

### A.1 What changed since §1–§18 were written

| # | Item | Then (this report, 14:57) | Now (measured 2026-12-11, evening) | Gate effect |
|---|---|---|---|---|
| 1 | Latest architecture | V1.3.1, **not** registered in the Docs Index (§3.1 Evidence 4) | **V1.3.3** — `AMSDP_RBAC_Multi_Tenancy_and_Self_Service_Onboarding_Architecture_V1.3.3.md`, 376,097 B / 3,826 lines, SHA-256 `19442DC1…FC32DB`, dated 2026-12-11; **registered** in the Docs Index with V1.3.2 as its preserved predecessor | Evidence 4 of §3.1 is repaired (it is registered, so it *has* been adopted as the working revision) but the **verdict is unchanged**: header line 12 still reads `REVISED — AWAITING PRODUCT OWNER APPROVAL`, line 15 still reads `IMPLEMENTATION: NOT AUTHORIZED`, the V1.3.3 matrix §8 acceptance block is still blank on purpose, and `docs/decisions/` holds **no** architecture-approval record (newest is `POB-27`, marked `RECORDED · NOT ACCEPTED`) |
| 2 | `GATE-IMPL` | per-phase instruction `AMSDP-VS-01-IMPLEMENTATION-01` | **`AMSDP-AI-DELEGATION-LOOP-001`**, standing, naming VS-01 and its WPA order (WPA-1 → WPA-12 → WPA-2 → WPA-3 → WPA-4 → WPA-5) | **`RECEIVED` — now standing.** It still does not unlock the slice: §3 of the same instruction says "Do not begin WPA-1 or behaviour-changing implementation until the required architecture approval is recorded", and §6 keeps every other gate per-act |
| 3 | `GATE-WPA1` | not authorised | unchanged — the standing delegation repeats the prohibition and keeps the gate per-act | **`NOT PASSED`** — unchanged |
| 4 | `GATE-TESTDB` | `amsdp_test` owned by `amsdp` | re-read today, read-only catalog query over the established SSH access: five databases — `amsdp` → owner `amsdp`, `amsdp_ci_repro` → `amsdp`, `amsdp_prepush_test` → `amsdp`, `amsdp_seq4_test` → `amsdp`, `amsdp_test` → `amsdp` | **`NOT PASSED`** — unchanged. The least-privilege role is still the missing element, and `docs/testing/AMSDP_PostgreSQL_Test_Database_Strategy_V1.0.md` line 120 says so itself: *"It needs its own approval (`CREATE ROLE`, a password, a `REVOKE`/`GRANT` review)"* |
| 5 | `GATE-PROTECTED-FE` | six frontend files carrying other packages' work | unchanged, re-measured: `M` `frontend/components/AppShell.js`, `M frontend/components/ui/Alert.js`, `M frontend/lib/auth.js`, `M frontend/pages/_app.js`, `M frontend/pages/index.js`, `?? frontend/pages/login.js`; plus untracked owner work in `frontend/components/public/`, `frontend/lib/public/`, `frontend/pages/public/`, `frontend/styles/public.css`, `frontend/tests/public-site.test.mjs` | **`NOT PASSED`** — unchanged, and the file set is byte-for-byte preserved |
| 6 | `GATE-MIG` | nothing requested | nothing requested | **`NOT PASSED (nothing requested)`** |
| 7 | Git | `HEAD` `4e1efe16…` | `HEAD` = `4e1efe1` = `origin/hackathon-mvp` (fetched today); 41 porcelain entries = **6 modified + 35 untracked, 0 staged** | No publication act performed (§14 untouched) |



### A.2 Preflight results — the ten mandatory items of delegation §3

| §3 item | Finding | Evidence class |
|---|---|---|
| 1 Repository and working tree | Windows `E:\amsdp`, branch `hackathon-mvp`, `HEAD` `4e1efe1` = `origin/hackathon-mvp`, 0 staged, 6 modified, 35 untracked (§A.1 row 7) | read |
| 2 PO baseline and decision records | `docs/decisions/AMSDP_Owner_Decisions_Baseline_10_December_2026_V1.0.md` (Part B, `POB-01`…`POB-26`) and `AMSDP_POB-27_Mandatory_Mobile_and_SMS_First_Authentication_Decision_Record_V1.0.md` (`RECORDED · NOT ACCEPTED`, 2026-12-11). **No architecture-approval record exists.** | read |
| 3 Approved Task List | `docs/plan/AMSDP_Numbered_Vertical_Slice_Task_List_V1.0.md`, 1,149 lines; gate register §4.1 lines 131–148; VS-01 §P1–P13 lines 242–301 | read |
| 4 Latest architecture and its real approval status | V1.3.3, `REVISED — AWAITING PRODUCT OWNER APPROVAL`, `DESIGNED · STATIC ONLY · NOT TESTED · NOT VERIFIED · NOT ACCEPTED`, `IMPLEMENTATION: NOT AUTHORIZED` (§A.1 row 1). The standing delegation states this status itself and forbids assuming `GATE-ARC` has passed (§3). | read |
| 5 VS-01 phase definition, acceptance, dependencies, gates | 7 measurable acceptance criteria (§P7), required evidence (§P8), gates ARC · WPA1 · TESTDB · MIG (+ IMPL, PROTECTED-FE conditional, PO-ACCEPT), phase status `PLANNED — NOT AUTHORIZED` (§P13) | read |
| 6 Existing implementation, previous reports | Presence re-measured, unchanged from §4.1: `permissions.py` 12,944 B · `audit.py` 3,082 B · `denial_audit.py` 9,860 B · `auth.py` 28,215 B · `test_safety.py` 23,512 B · `conftest.py` 16,125 B · `test_test_safety_guard.py` 31,778 B. The **route → capability → tenant-source inventory is still `MISSING`** — it is the `GATE-WPA1` deliverable, not something this addendum may manufacture (§3.2) | presence only |
| 7 Owner-authored, protected, untracked, in-progress files | §A.1 row 5. All preserved; none opened for writing | read |
| 8 Migrations, DB environments, safeguards, deployment boundary | Application database `amsdp` at Alembic `d1a4c7e92b38` (read-only read); fail-safe harness present (`test_safety.py`, `conftest.py`, `_tools/amsdp_test_db_env.ps1`); Ubuntu host `~/amsdp` at `90a081f`, an **ancestor** of the published `4e1efe1` — the host is *behind*, not diverged, so a later deployment would be a fast-forward, and §15.4 B preservation still applies | read |
| 9 Unresolved PO decisions affecting the next slice | `Q-P` (password-plus-OTP vs OTP-only, and existing accounts without a mobile), `Q-A` (SMS provider), `Q-O` (the retained `email` column's purpose), `Q-S` (OTP policy numbers) — V1.3.3 matrix §5 and architecture §W.6; plus `B-1` (least-privilege test database), `B-2` (messaging provider), `B-3`/`B-4` (protected frontend files) | read |
| 10 Preflight verdict | **`BLOCKED` at `GATE-ARC`.** The first act of VS-01 — even the read-only `WPA-1` inventory — is not permitted until the Product Owner records approval of a reconciled architecture. §A.3 states every gate; §A.4 states the smallest act that unblocks each | — |

### A.3 Gate ledger (Task List §4.1 vocabulary)

| Gate | Scope in this slice | Status | Evidence | What passes it |
|---|---|---|---|---|
| **GATE-ARC** | whole slice | **`FAIL`** | §3.1 (evidence 1, 2, 3, 5) re-confirmed against V1.3.3; §A.1 row 1 | A dated Product Owner approval of the reconciled architecture (the V1.3.3 matrix §8 acceptance block, or an equivalent record) — a **Product Owner** act |
| **GATE-WPA1** | `WPA-1` route inventory | **`FAIL`** (unauthorised) | §3.2; delegation §3, §5, §6 | Product Owner authorisation of the **read-only** inventory, *after* `GATE-ARC`; then the inventory artefact itself |
| **GATE-IMPL** | VS-01 + named WPAs | **`PASS`** (standing) | §3.5; `AMSDP-AI-DELEGATION-LOOP-001` §5, §7 | already passed; grants nothing beyond the two gates above |
| **GATE-TESTDB** | every DB-backed test | **`FAIL`** (partial) | §3.3; §A.1 row 4 | a least-privilege role scoped to a dedicated test database, plus a recorded approval (`B-1`) |
| **GATE-MIG** | session/revocation storage, uniqueness index | **`NOT APPLICABLE`** at this point | §3.4; §6.2 (the uniqueness constraint already exists) | a named, forward-only, idempotent migration approval *if* a later increment needs one |
| **GATE-SEED** | none | **`NOT APPLICABLE`** | no seed or backfill is proposed | — |
| **GATE-BIZDATA** | `R-2` role-value move, `R-3` alias removal — both **out** of VS-01 (§P5) | **`NOT APPLICABLE`** | VS-01 §P5 | a separate per-act approval, in a later phase |
| **GATE-CRED** | none | **`NOT APPLICABLE`** | no `.env`, credential or provider-secret change | — |
| **GATE-MSG** | none in VS-01 (VS-04/VS-12 concern) | **`NOT APPLICABLE`** | VS-01 §P5; Task List §5.1 | provider selection, later (`B-2`) |
| **GATE-PAY** | none | **`NOT APPLICABLE`** | VS-13 is the payment phase | — |
| **GATE-PROTECTED-FE** | conditional — needed only if `AppShell.js` / `pages/login.js` are edited (§P11) | **`FAIL`** (not granted, and owner work is in flight) | §3.6; §A.1 row 5 | a per-act Product Owner authorisation naming the files (`B-3`, `B-4`) |
| **GATE-PUB** | none this task | **`NOT APPLICABLE`** (standing, unused) | 0 staged, `HEAD` unchanged | `.clinerules` §14, when there is something complete to publish |
| **GATE-DEPLOY** | none this task | **`NOT APPLICABLE`** (standing, unused) | nothing published to deploy | `.clinerules` §15, after a published change exists |
| **GATE-PO-ACCEPT** | VS-01 deliverable | **`PENDING`** | §1, §17 | Product Owner signature — never the agent's |

### A.4 The smallest Product Owner act that unblocks each blocker

1. **`GATE-ARC`** — sign the V1.3.3 acceptance block (or issue an equivalent dated approval record) and say so; the
   revision is already registered in the Docs Index, so no further document work is required for the *registration*
   half. `Q-P`(a) — password-plus-OTP or OTP-only — is the one question that changes what §I.3 of the architecture
   must say, so it is the natural first item to decide alongside the approval.
2. **`GATE-WPA1`** — authorise the read-only inventory after (1). One sentence naming `WPA-1` and its read-only boundary
   is sufficient; the artefact then follows in one pass.
3. **`GATE-TESTDB`** — approve `B-1`: the least-privilege role for the test database. `amsdp_test` already exists and is
   already at the application revision `d1a4c7e92b38`; what is missing is the role and the recorded approval.
4. **`GATE-PROTECTED-FE`** — only if VS-01 §P11's expiry→re-login work must land in `AppShell.js` or `pages/login.js`.
   Not requested here, because the slice cannot start.

### A.5 Stop

No `WPA-1`, no `WPA-12`, no `WPA-2`…`WPA-5`, no test run, no migration, no seed, no business-data change, no deployment, no commit and no push were performed by this preflight. The tree contributes
only this addendum. VS-01 remains **`BLOCKED`**, and the next act is the Product Owner's, not the agent's.

### A.6 Governance and skill compliance for this addendum (`.clinerules` §6)

- **Domains applied** (§4 routing): documentation (§11, §12), backend/authorisation & multi-tenancy (§P4, §P9 of the
  Task List were read, not changed), deployment/infrastructure (§13.3, §13.4, §15.4 B), Git (§14, unused).
- **Documents read for this act:** the Task List (§4.1 gate register lines 131–148, §5.1–§5.4, VS-01 §P1–§P13), the
  V1.3.3 architecture header, the Docs Index rows for VS-01 and V1.3.3, `docs/decisions/` and `docs/architecture/`
  listings, the PostgreSQL test-database strategy, and this report's own §1–§4.
- **Skills:** none installed in this workspace (§5 of `.clinerules`); governance documents used instead, and no skill
  is claimed.
- **Non-negotiables held:** no secret read, quoted or committed; no UI-based authorisation relied on; no cross-tenant
  behaviour changed; nothing deleted or rewritten in the audit trail; no schema change; no unverified capability
  claimed — every gate above is labelled from an artefact produced today, not from memory.
- **Database acts:** two read-only catalog reads (`pg_database` owners; `alembic_version` of `amsdp`). No rows of
  application data were read, and nothing was created, altered, migrated, seeded or dropped.
- **Where written:** `docs/implementation/AMSDP_VS-01_IMPLEMENTATION_REPORT_V1.0.md`, addendum A, in place — no
  migration, so no manifest entry; the Docs Index row and a new revision block are updated in the same task.

---

## Addendum B — Development database and demo-data identity, measured read-only

**Date:** 2026-12-11. **Authority:** Product Owner instruction `AMSDP-PO-DB-DEMO-AUTH-01` (*Development Database and
Existing Demo Data Authorization*). **Nature of this addendum:** it records the checks that instruction §3 makes
**mandatory before any change**, plus the read-only demo-data inventory its §2.2 and §7 permit. **It performs no write.**
It does not lift `GATE-ARC` and it does not start VS-01.

### B.1 What the instruction changed, and what it did not

| # | The instruction says | Effect here |
|---|---|---|
| 1 | No production database exists; the data is demonstration data; Cline may work directly with the development database on the Ubuntu PC (§1, §2, §12) | **Recorded.** It removes the standing question "may I touch the development data at all?" — not the gates |
| 2 | The environment must be positively identified before changes, and identity is never inferred from a database name (§3) | **Performed** — §B.2 carries all eight confirmations |
| 3 | Existing demo data may be inspected and reused; do not invent a parallel business dataset (§2.2, §3) | **Performed** — §B.3 is that inventory, and it is the dataset implementation will build on |
| 4 | Demo records may be updated, replaced or removed, and seed scripts may change, within approved scope (§4, §5) | **`GATE-BIZDATA` and `GATE-SEED` now stand authorised for demo data** — §B.4 |
| 5 | Migrations needed by an approved slice may be created and executed, without per-migration PO permission (§5, §10) | **Standing authority, unchanged discipline** — forward-only, never edit an applied migration, confirm the target, back up first (§5.1–§5.8) |
| 6 | The test-database safety gate is **not** waived; no automated test may reset, truncate or corrupt the development database; DB-writing automated tests need isolation (§6) | **`GATE-TESTDB` unchanged and still `FAIL`** — §6 says so in as many words |
| 7 | Every gate in §9 remains in force | **`GATE-ARC` and `GATE-WPA1` are still `FAIL`**, so VS-01 is still `BLOCKED` (§B.4) |
| 8 | `Q-P` must not be guessed; implement only what does not depend on it (§7) | **Held.** Nothing was implemented, so nothing depends on `Q-P` yet |

### B.2 The eight §3 confirmations

| Confirmation required | Measured finding | How |
|---|---|---|
| Ubuntu development host and repository | `192.168.68.108`, `pwd` = `/home/shomonrobie/amsdp`, branch `hackathon-mvp`, `HEAD` **`90a081f`** — an **ancestor** of the published `4e1efe1`, i.e. *behind*, not diverged | `ssh` read (`pwd`, `git rev-parse`) |
| Database server | PostgreSQL inside compose service **`db`**, data directory `/var/lib/postgresql/data`, `pg_is_in_recovery()` = **`f`** — a primary, not a standby and not a replica of anything | `docker compose ps`, `psql` |
| Database name | **`amsdp`** — `current_database()` | `psql` |
| Owner and execution role | database owner and `current_user` are **both `amsdp`** — the application's own owner role, exactly what `GATE-TESTDB` objects to for *automated* work | `psql` |
| Application connection configuration | `.env` carries **exactly three keys** — `POSTGRES_PASSWORD`, `AMSDP_DEMO_PASSWORD`, `AMSDP_PUBLIC_BASE_URL` (**names only recorded here; no value was read, printed, copied or stored**). There is **no `DATABASE_URL` and no `AMSDP_TEST_MODE` key**, so the compose default applies: `postgresql+psycopg2://amsdp:***@db:5432/amsdp` — in-network host `db`, port `5432`, database `amsdp` | `.env` key names; `docker-compose.yml` line 28 |
| Current migration revision | **`d1a4c7e92b38`** (single row) — identical to the value read in §A.2 item 8, so nothing migrated between the two reads | `psql` |
| Target is the AMSDP development database | 35 tables in `public`, every one an AMSDP domain table (`organizations`, `branches`, `staff_users`, `doctors`, `patients`, `appointments`, `queue_*`, `audit_events`, `voice_packs`, …). No foreign or third-party schema present | `information_schema.tables` |
| No production database is being accessed | One PostgreSQL instance, inside the compose project. Its databases are `amsdp`, `amsdp_test`, `amsdp_ci_repro`, `amsdp_prepush_test`, `amsdp_seq4_test`, `postgres`, `template0`, `template1` — **all owned by `amsdp`**. No second server is configured and no external DSN is reachable | `pg_database` |

**Published port, unchanged and still open.** `db` is published as `0.0.0.0:5433->5432`, so the database is reachable
from the LAN on `5433`. That is the **open PO-10 decision**
(`docs/deployment/AMSDP_PostgreSQL_Exposure_and_Host_Access_Plan_V1.0.md`) and this instruction does not touch it. Every
read in this addendum used `docker compose exec` over SSH — the container path, no published port, no password argument.

### B.3 Read-only inventory of the existing demonstration data

Aggregates only — **no row was selected and no personal field was retrieved.** These are counts, not records.

| Table | Rows | Note |
|---|---|---|
| `organizations` | **422** | the tenant key is `organization_id`, as `.clinerules` §3 requires |
| `branches` | **268** | |
| `staff_users` | **1,749** | `status` `active` **1,672** / `inactive` **77** |
| `doctors` | **605** | |
| `patients` | **2,994** | |
| `appointments` | **2,401** | |
| `queue_entries` | **53** | |
| `audit_events` | **21,310** | append-only; counted, never read, never written |
| `staff_capability_grants` | **1** | |

**The finding that matters for VS-01 / VS-04 / `POB-27`:**

| Measure on `staff_users` | Value |
|---|---|
| `mobile` is **NULL or blank** | **1,720 of 1,749** (98.3 %) |
| `mobile` present — every one of them **11 digits** | **29** |
| Distinct `organization_id` among those 29 | **1** — a single tenant |
| `email` is **NULL or blank** | **1,749 of 1,749** (100 %) |
| Column shape | `mobile varchar(30) NULL`, **no unique index**; `username varchar(100) NOT NULL` with the **global** `staff_users_username_key` |
| Verification columns | **none exist today** — no `mobile_verified_at`, no `email_verified_at`, and no `is_active` (row state is `status varchar(20)`) |

Asymmetry worth stating plainly: `patients.mobile` is already `NOT NULL` (`backend/common/models.py` line 471) while
`staff_users.mobile` is nullable (line 209). The mandate therefore has to close a gap on **staff**, and it has to close it
on data that mostly carries no mobile value yet.

### B.4 The gate ledger after this instruction

Only the gates the instruction actually speaks to move. Nothing else is reclassified.

| Gate | Was (§A.3) | Now | Basis |
|---|---|---|---|
| `GATE-ARC` | `FAIL` | **`FAIL` — unchanged** | §9; V1.3.3 is still `REVISED — AWAITING PRODUCT OWNER APPROVAL` |
| `GATE-WPA1` | `FAIL` | **`FAIL` — unchanged** | §9; no route inventory exists and none may be manufactured |
| `GATE-IMPL` | `PASS` (standing) | `PASS` (standing) | supplemented by this instruction (§10) |
| `GATE-TESTDB` | `FAIL` (partial) | **`FAIL` — unchanged**, re-affirmed by §6 | automated DB-writing tests still need an isolated, least-privileged target |
| `GATE-MIG` | `NOT APPLICABLE` | **standing authority, per-migration discipline** | §5, §10 — no per-migration PO request, but §5.1–§5.8 apply in full and an applied migration is never edited |
| `GATE-SEED` | `NOT APPLICABLE` | **standing authority — development seeds** | §2.6, §4 — seed scripts may be created or modified so a fresh environment reflects approved architecture |
| `GATE-BIZDATA` | `NOT APPLICABLE` | **standing authority — demo data only** | §4, §10, with §8's preconditions: record the affected tables, justify it, snapshot where practical, confirm the target, record the result |
| `GATE-CRED` | `NOT APPLICABLE` | `NOT APPLICABLE` — unchanged | §9; `.env` and credentials are still not to be changed (`.clinerules` §15.3) |
| `GATE-MSG` | `NOT APPLICABLE` | `NOT APPLICABLE` — and reinforced | §4: no fabricated SMS delivery, OTP success or provider response |
| `GATE-PAY` | `NOT APPLICABLE` | `NOT APPLICABLE` | — |
| `GATE-PROTECTED-FE` | `FAIL` | **`FAIL` — unchanged** | §8: owner-authored frontend files and unrelated work are not to be overwritten |
| `GATE-PUB` | `NOT APPLICABLE` | `NOT APPLICABLE` (standing, unused) | 0 staged, `HEAD` unchanged |
| `GATE-DEPLOY` | `NOT APPLICABLE` | `NOT APPLICABLE` (standing, unused) | nothing published to deploy |
| `GATE-PO-ACCEPT` | `PENDING` | `PENDING` | §12: this instruction grants no acceptance |

**Consequence, stated without softening: VS-01 is still `BLOCKED` at `GATE-ARC`.** This instruction removed a *future*
blocker — authority over the development data — and left the *present* one untouched: architecture approval. The first act
of VS-01, the read-only `WPA-1` inventory, remains unauthorised.

### B.5 A correction to my own earlier record, found by measurement

The V1.3.3 completion report and §A.2 of this addendum described `email_verified_at` as an **existing** column with **no
writer**. That is wrong, and the measurement says so: the column **does not exist** in the development database, it
appears **0 times** anywhere under `backend/`, and V1.3.3 introduces it only through the **planned** migration `M-3b`
(architecture lines 91, 121, 345, 2986). Corrected statement, superseding the earlier wording:

- `email` **does** exist, is nullable, and is empty on **all 1,749** demonstration accounts — so `Q-O`'s question (what the
  retained email column is for) is real and stands.
- `mobile_verified_at` and `email_verified_at` **do not exist yet**; they arrive with `M-3b`. Nothing can be "left
  unwritten" today, and no claim about those columns can be tested until `M-3b` runs.
- `R-1` (staff `mobile` nullable) is confirmed unchanged, and is the constraint `M-3b` will have to add.

### B.6 What the 1,720 figure hands to the Product Owner

It is not a defect report; it is the size of a decision only the Product Owner can take.

1. Once `M-3b` adds `NOT NULL` plus canonical-mobile uniqueness, **1,720 of 1,749 demonstration accounts cannot satisfy
   it.** The options are a demo-data backfill of that size, a scoped retirement of a subset (the 77 `inactive` accounts are
   the obvious candidates), or a staged constraint. That choice is `Q-P`-adjacent and is **not** taken here.
2. **29 accounts, in one tenant**, are the only ones that could satisfy a mobile-first sign-in as the data stands. Any
   later "sign-in works" claim made against this database must name the account and the tenant it used.
3. `Q-P`(a) — password-plus-OTP or OTP-only — decides whether those 1,720 rows must keep a password path, which changes the
   shape of the same backfill. It remains the first question, and it is unguessed (§7).

No mobile number was invented, no account was marked verified, and no OTP or SMS outcome was fabricated (§4, §7).

### B.7 What was not done, and the state left behind

- **No write of any kind.** No `INSERT`, `UPDATE`, `DELETE`, `CREATE`, `ALTER`, `DROP`, `GRANT` or `VACUUM` was issued.
  Every statement was a read: `docker compose ps`, `pwd`, `git rev-parse`, `information_schema` / `pg_database` /
  `alembic_version` selects, `\d staff_users`, and `GROUP BY` aggregates.
- **No migration created or executed**; `alembic_version` remains `d1a4c7e92b38` — start and end revision identical.
- **No seed script created or modified.**
- **No demo record changed** — no approved slice is running yet (`.clinerules` §15.3, and §12 of the instruction).
- **No backup was required**, since nothing was modified; §8's snapshot precondition binds a transformation, and no
  transformation occurred.
- **No protected frontend file, application code or unrelated working-tree work touched**; no commit, no push, no
  deployment. `HEAD` `4e1efe1` = `origin/hackathon-mvp`, 0 paths staged.
- **Verification status: `INSPECTED`, nothing more.** Per §11 of the instruction, no database operation in this addendum is
  reported as `TESTED` or `VERIFIED`.

### B.8 Governance and skill compliance (`.clinerules` §6)

- **Domains applied** (§4 routing): multi-tenant data and DB schema/migrations (§13.4, §13.5), audit and data integrity
  (the audit trail was counted, never read or written), deployment/infrastructure (§13.3 container path, §15.4 B
  preservation), documentation (§11 placement, §12 reading).
- **Documents governing this act:** the instruction `AMSDP-PO-DB-DEMO-AUTH-01` itself; `.clinerules` §13 (established
  environment facts — consulted, not re-asked), §3 (secrets, audit trail, tenant key), §15.3 (what a deployment does *not*
  authorise); the V1.3.3 header and its `M-3b` rows; this report's own §A.
- **Skills:** none installed (`.clinerules` §5); governance documents used instead, and **no skill is claimed**.
- **Non-negotiables held:** no secret read, printed or stored — only `.env` **key names** were listed and the DSN is shown
  with the password elided; `organization_id` remains the only tenant key; no cross-tenant read was attempted, because the
  inventory is aggregate-only and tenant-blind by construction; `audit_events` was counted, never read or written; no UI
  element was relied on for authorisation; nothing was deleted.
- **Where written:** `docs/implementation/AMSDP_VS-01_IMPLEMENTATION_REPORT_V1.0.md`, Addendum B, in place — no migration,
  so no manifest entry; the Docs Index row and a new revision block are updated in the same task.

---

## Addendum C — `GATE-ARC` PASS, and `WPA-1` executed read-only (2026-12-11)

**Authority.** `docs/decisions/AMSDP_POB-28_Q-P_Resolution_and_Architecture_V1.3.3_Approval_Decision_Record_V1.0.md`
— §B.1 (architecture V1.3.3 approved), §B.3 row 5 (`GATE-ARC` confirmed), §C.1 (`WPA-1` explicitly authorised *as a
read-only act*) and §C.4 (hand-off: produce the inventory, then reassess the remaining gates). §1–§18 and Addenda A and B
of this report are **preserved unchanged**; this addendum is appended, not substituted.

### C.1 `GATE-ARC` — **PASS**

`POB-28` §B.3 row 5 records the confirmation against the PO Review Matrix **§9.1**, and the architecture document
V1.3.3 carries the dated approval overlay at line 17. VS-01's precondition therefore reads: architecture approved, `Q-P`
answered (§5.1), **`GATE-ARC`: PASS**.

### C.2 `WPA-1` — executed, and executed only as a read-only act

`WPA-1` ran against the seven authorisations of `POB-28` §C.1 and produced one deliverable:

`docs/implementation/AMSDP_WPA-1_Route_and_Capability_Inventory_and_Completion_Report_V1.0.md`

**What it measured.** All **171** route definitions in `backend/` production modules, each with method, mounted path,
source line, read/write class, deciding capability, tenant-context source and coverage class. The totals were reconciled
against the running services' `openapi.json` on ports 8110–8117 — **168 live operations against 171 static definitions**,
with all 3 differences named (two `include_in_schema=False` health probes and `backend/app`'s `GET /`). No route is
unaccounted for in either direction.

**How all 171 classified:**

| Class | Count | Meaning |
|---|---|---|
| `C` | 124 | a capability is declared on the route |
| `C*` | 9 | a capability is decided in-handler via `check_granted`, so the refusal is audited |
| `S` | 4 | authenticated, self-record only, no capability by design |
| `P` | 7 | public by design |
| `A-DOC` | 7 | no capability, absence documented as intent |
| `A!` | 20 | no capability, and that is a deficiency |
| **Total** | **171** | 133 capability-decided · 27 no-capability · **20 deficiencies** |

**What it found.** Twelve numbered findings in `§F` of the report — two **High**, four Medium, four Low, two
Informational — plus the enumerated `A!` set (`F-7`) and a severity summary (`F-8`). The two High findings:

- `F-1` — `org.create` is held by `org_admin` as well as `super_admin` (`permissions.py:54`), and row 22
  (`POST /api/v1/orgs`) cannot scope-check an organization it is creating, so a tenant administrator can provision
  unbounded, unbilled organizations — while `GET /orgs` filters them out of that administrator's own list.
- `F-2.3` — ten scheduling reads (`101, 102, 104, 105, 110, 111, 113, 116, 117, 118`) decide no capability, exposing
  every doctor's timetable, leave blocks with their reasons, and the **organization-wide** schedule-change request list to
  any authenticated user of the tenant. Tenant scoping itself is correct throughout.

Medium: `F-2.1` (staff user read exposes colleague e-mail/mobile to every role), `F-2.4` (branch reads open while
`branch.read` is held by one role and missing from `org_admin`), `F-3` (`appointment.modify` decides seven distinct acts
including tracking-token issue), `F-4` (namespace wildcards). Low: `F-2.2`, `F-2.5`, `F-2.6`, `F-5`. Informational:
`F-6`, `F-1.2`.

**Two corrections the report makes against itself, and leaves visible:** the `slip/print` row reclassified from `A!` to
`C*` (signature-only scanning under-reports in-handler decisions, so all 27 no-capability rows were then read in the
body), and a withdrawn claim that no seeded role held `platform.admin` (refuted by `super_admin`'s
`*PLATFORM_CAPABILITIES` grant at `permissions.py:40`). A third self-correction was made in `§C.4` during the writing of
`§F-4`: an earlier reading claimed that adding `doctor.read` would open doctor creation/update on rows 80/83; the
`check()` matching rule (`permissions.py:241–245`) shows the opposite asymmetry — a role-side `doctor.*` satisfies
narrower names, never wider ones, so the real trap is that decomposing the namespace **fails rows 80/83 closed** until
### C.3 The remaining gates, reassessed — and two of them are still unmet

| Gate | State after `WPA-1` | Basis, and what it means for VS-01 |
|---|---|---|
| `GATE-ARC` | **PASS** | `POB-28` §B.3 row 5; Matrix §9.1 |
| `GATE-WPA1` (route inventory exists, complete, evidence-backed) | **PASS** | 171/171 classified, totals reconciled against the live `openapi.json` (168 + 3 named) — two independent artefacts agreeing |
| `GATE-TESTDB` | **UNMET — unchanged** | §13.5 of `.clinerules`: a dedicated least-privilege test database is itself a data act needing its own approved plan. No test was written or run against `amsdp`; no role, database or credential was created |
| `GATE-PROTECTED-FE` | **UNMET — unchanged** | No protected-frontend verification harness exists, so the regression consequences in `F-2.1`, `F-2.3` and `F-2.4` are static inference from role → capability → screen need. `WPA-1` says so in its own text and does not claim otherwise |
| `Q-A` (SMS provider) · `Q-O` (email as optional profile field) · `Q-S` (OTP policy numbers) | **OPEN — unchanged** | Owner decisions; untouched by this addendum |
| `Q-P`(c) → `R-P28-1` (ambiguous mobile) | **OPEN** | `POB-28` §E; one ruling needed before `WPA-13` |

**The consequence, stated plainly for VS-01.** Its authorization work is now **unblocked for design and unblocked for
editing**, but **not yet unblocked for proof**: any claim that "role X now receives 403/404 on route Y" requires
`GATE-TESTDB`, and any claim about which screen breaks when a gate is added requires `GATE-PROTECTED-FE`. Two High
findings, four Medium and four Low are recorded and **none of them is fixed** — `WPA-1` is an inventory, and fixing is
`WPA-2` onward, each needing its own authorisation.

### C.4 What Addendum C does not do

- It does **not** start VS-01, and it does **not** reclassify any VS-01 gate as passed except `GATE-ARC` and `GATE-WPA1`,
  both on `POB-28`'s authority.
- It records **no code, frontend, schema, migration, seed, data or deployment change**. `WPA-1` was read-only: no file
  outside `docs/` was modified.
- It does **not** approve any finding's remedy, does **not** introduce `doctor.read`, `schedule.read` grants,
  `branch.read` grants or any capability change, and does **not** touch `D-PICK-1`.
- It does **not** close `Q-A`, `Q-O`, `Q-S` or `R-P28-1`.
- It claims **no skill usage**: `.clinerules` §5 lists no installed skill package, and governance documents were used
  instead.

### C.5 Governance and skill compliance (`.clinerules` §6)

- **Domains applied (§4 routing):** authentication/RBAC (Business Rules §7–8, `backend/common/permissions.py`);
  multi-tenant data (org/branch scope checks); backend API/service endpoints (Business Rules II–X); documentation (§11
  placement, §12 reading — the Docs Index was read first, and this addendum's registration is added to it in the same
  task).
- **Documents read and cited:** `.clinerules` §3, §4, §5, §6, §7, §11, §12, §13.5; `POB-28` §B.1, §B.3, §C.1–§C.4, §D.2,
  §E; the V1.3.3 header and its reconciliation records; this report's own §A–§18 and Addenda A/B; the WPA-1 report in
  full.
- **Skills:** none installed (`.clinerules` §5) — **no skill is claimed**, and the compliance section states the
  governance documents used instead.
- **Non-negotiables held (§3):** no secret, token or credential read, printed or stored; `organization_id` remains the only
  tenant key; every cross-tenant path recorded was found already failing closed to 404, and the inventory reports no
  cross-tenant breach; the audit trail was neither read, written nor altered; no UI element was treated as an
  authorization boundary; no denial was reported as silently swallowed, and the in-handler `C*` routes were checked
  precisely because they must record denials; nothing was deleted, truncated or rewritten; no schema change, therefore no
  migration owed.
- **Evidence standard (§7):** the route **totals** are `VERIFIED` (static scan and live `openapi.json` agreeing, with the
  difference named). The **classification** is `IMPLEMENTED`-level evidence about code. The **behaviour** of every gate is
  unverified, because `GATE-TESTDB` and `GATE-PROTECTED-FE` are unmet — and no row in this addendum is presented as
  `TESTED`.

### C.6 Verification record for this addendum

- **Where written:** `docs/implementation/AMSDP_VS-01_IMPLEMENTATION_REPORT_V1.0.md`, **Addendum C**, appended in place
  after Addenda A and B. No migration, so no migration-manifest entry; the Docs Index row and its revision block are
  updated in the same task.
- **What was executed:** reading, and read-only HTTP `GET` of `openapi.json` on the eight service ports. Nothing else: no
  database statement, no authenticated API call, no browser run, no build, no test, no commit, no deployment.
- **State left behind:** application code, frontend, schema, data and deployment **unchanged**; `alembic_version`
  unchanged; no branch, tag or remote modified by this addendum.



---

## Amendment A-1 (2026-12-11) — attribution corrected, and the gate ledger has moved

Added under Product Owner directive `AMSDP-PO-EXECUTION-RESUME-01`. This report's gate findings were **correct when measured** and are preserved; three of the six gates have since been passed by separate Product Owner acts, and one attribution error is corrected here.

### A-1.1 Attribution — corrected

§2.2 and §13.2 described the 6 modified and 26 untracked entries as *"other work packages in flight"* and *"uncommitted work belonging to other packages"*. **Corrected: they are earlier turns of this same delegation loop, written by Cline.** Cline is the only worker in this repository (`.clinerules` §14); no external contributor exists, and no part of the tree was ever awaiting collection from one. The packages named are the public-website package and the architecture V1.2→V1.3.3 documentation chain, both Cline's. Full accounting: `docs/audit/AMSDP_Working_Tree_Change_Inventory_11_December_2026_V1.0.md`.

### A-1.2 The gate ledger, re-measured

| Gate | §3 status | Status at 2026-12-11 | Decisive evidence |
|---|---|---|---|
| `GATE-ARC` | NOT PASSED | **PASSED** | `POB-28` (2026-12-11) records Product Owner approval of **Architecture V1.3.3** |
| `GATE-WPA1` | NOT PASSED | **PASSED / CLOSED** | `WPA-1` route-and-capability inventory completed read-only; `docs/implementation/AMSDP_WPA-1_…Report_V1.0.md` |
| `GATE-IMPL` | RECEIVED | **RECEIVED (standing)** | `AMSDP-AI-DELEGATION-LOOP-001` plus directive `AMSDP-PO-EXECUTION-RESUME-01` §4–§5, which delegates routine work in the approved task list |
| `GATE-TESTDB` | NOT PASSED (partial) | **PASSED** | Least-privilege role `amsdp_test_runner` (`NOSUPERUSER NOCREATEDB NOCREATEROLE NOBYPASSRLS`) on `amsdp_test`, proven in-connection; `_tools/amsdp_test_db_env.ps1` defaults to it. See `POB-29` record §11.1 |
| `GATE-MIG` | NOT PASSED | **NOT PASSED — unchanged** | No migration approved; VS-01 proposes none |
| `GATE-PROTECTED-FE` | NOT PASSED | **PASSED for this slice** | Directive §4–§5 delegates routine frontend changes inside an approved task; the files it protects are Cline's own public-website work, now correctly attributed |

**Consequence:** the `BLOCKED` verdict in §1 was correct on the evidence of that moment and is now **superseded**. VS-01 may proceed; its implementation and evidence are recorded in `AMSDP_VS-01_*` successor documents rather than by rewriting this one.

