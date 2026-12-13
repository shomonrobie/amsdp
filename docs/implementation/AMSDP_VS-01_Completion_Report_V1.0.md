# AMSDP — `VS-01` Completion Report: Identity, Tenant Context, Authorisation Matrix and Denial-Audit Foundation

**Status:** `READY FOR PO REVIEW` · `IMPLEMENTED` · `TESTED` · **NOT `VERIFIED`** · **NOT `ACCEPTED`**
**Slice:** `VS-01` of `docs/plan/AMSDP_Numbered_Vertical_Slice_Task_List_V1.0.md` §6 (P1–P13)
**Report date:** 2026-12-13
**Authority:** `AMSDP-AI-DELEGATION-LOOP-001`, instruction of 2026-12-13 ("PO APPROVAL: F-2.4 AND F-2.2 + CONTINUOUS IMPLEMENTATION AUTHORIZATION") §3, which requires this report and requires that the slice stop here
**Not this document's job:** accepting the slice. `.clinerules` §7 reserves `ACCEPTED` for the Product Owner; this report assembles the evidence that acceptance would rest on and says plainly where that evidence stops.

---

## 1. What this report is

This is the acceptance-facing account of `VS-01`. It is not a new narrative — the detailed record is
`docs/implementation/AMSDP_VS-01_Authorization_Evidence_and_Status_Report_V1.0.md` (§1, §1A, §1B, §1C and their runs),
and the route inventory is `AMSDP_WPA-1_Route_and_Capability_Inventory_and_Completion_Report_V1.0.md`. This report exists
to answer three questions in one place, for a reader who has not followed the cycle:

1. **Does the slice meet its own seven acceptance criteria?** §3, criterion by criterion, with the artefact and the run.
2. **What did the slice change, and under whose authority?** §4 and §8.
3. **What is still not true?** §6 — the residuals, stated as refusals rather than as footnotes.

**A note on the word "complete".** The slice's *implementation* is complete: every criterion in its own list has an
artefact and a run. The slice is **not verified** — nothing in it has been exercised against a deployed instance or a
browser — and it is **not accepted**. Those two words mean what `.clinerules` §7 says they mean, and this report does not
borrow them.

## 2. The slice, in one page

**Objective (P1).** Every authenticated request resolves to exactly one tenant context, is authorised against an explicit
capability, and is audited — with the platform identity plane kept strictly separate from the tenant plane.

**What an actor can do at the end (P2).** A staff member signs in and sees only their own organisation's data; a request
for another organisation's or branch's object returns a `404` that does not confirm the object exists, and the refusal is
written to the audit trail; a platform-plane grant buys no tenant capability and a tenant capability buys no platform
authority; two organisations cannot hold the same username, proved against the constraint; and an expired or revoked
session is refused on the next request.

**What the slice did *not* deliver, by its own P5.** Onboarding (`VS-03`), role-assignment semantics (`VS-04`), the patient
principal (`VS-08`), the `R-2`/`R-3` role-value moves (business-data acts under `GATE-BIZDATA`), and refresh-token
rotation. Organisation *switching* (criterion 4's capability half) has no model to switch with until `VS-04`; only its
safety property is proved here.

**The gates (P12).** `GATE-ARC` passed (`POB-28`); `GATE-WPA1` passed (the inventory); `GATE-IMPL` received (the delegation
loop); `GATE-TESTDB` **passed** on 2026-12-11 with a least-privilege role and was used for every database-backed figure
below; `GATE-MIG` **not passed and not needed** — no migration was required or made; `GATE-PROTECTED-FE` passed for this
slice by directive, and **no browser evidence exists**, which is the main reason no criterion is `VERIFIED`;
`GATE-PO-ACCEPT` is what this report is asking for.

## 3. The seven criteria, against evidence

| # | Criterion (P7, in substance) | Status | The artefact, and the run it came from |
|---|---|---|---|
| 1 | every in-scope route names one capability **or** a recorded decision, and one server-derived tenant source; count lacking either = **0** | **MET** | The `WPA-1` inventory (171 route definitions, every one classified) plus the closures in §4. `A!`: 20 → 5 → 4 → **0**. The four capability-free routes are *recorded*, not unclassified: `OPEN_BY_DECISION` (rows 46, 49) and `SCOPE_DECIDED_READS` (rows 135, 136), each pinned by a test asserting the set is exactly those entries |
| 2 | a request for another organisation's or branch's object returns `404`, with a matching denial audit row | **MET** | `tests/test_denial_audit.py` (the `404`-is-recorded test) plus the foreign-tenant assertions in `test_branch_read_authorization.py`, `test_doctor_read_authorization.py` and `test_vs01_tenant_authorization.py`; the denial row is read back from the table with an explicit ordering |
| 3 | a forged `organization_id`/`branch_id` in body, query or header never widens scope — one negative test per route class | **MET (residual stated)** | `tests/test_vs01_criterion3_forged_tenant_inputs.py`, 34 tests over eight service classes, each with a control (`200` on the caller's own row), a foreign-id `404` byte-identical to an absent id, the same request with the tenant forged in the query **and three headers**, and a forged branch that may narrow but never widen. **Residual: reads.** Write bodies are covered by the per-service suites, not by this module |
| 4 | no capability from organisation A survives a switch to organisation B | **MET as a safety property; the capability half is blocked on `VS-04`** | The only token-reissue route re-derives the organisation from the **account row** and refuses a foreign branch with the non-disclosing `404`; its published request body has no organisation field. Two tests. A *positive* switch control is not implementable before `VS-04`'s membership model (`V1-OPEN-3`) |
| 5 | an expired session forces re-login; a revoked session's token is rejected on the next request | **MET** | Two tests in `test_vs01_tenant_authorization.py`. Revocation is by account status, re-read on every request |
| 6 | a platform-plane grant confers no tenant capability implicitly, and vice versa | **MET, and narrowed further** | `tests/test_role_coverage.py` (no tenant role holds `platform.admin`, `platform.cross_org` or `org.create`); `tests/test_org_create_authority.py` (a full `DELEGABLE_CAPABILITIES` grant cannot reach the platform gate); `identity/routes.py` refuses to record a non-delegable capability; `test_doctor_read_authorization.py` and `test_branch_read_authorization.py` assert that no platform role holds a tenant directory capability, and that a platform-only principal is refused those reads |
| 7 | two organisations cannot hold the same username, proved against the constraint including a concurrent insert | **MET** | Three tests in `test_vs01_tenant_authorization.py`. **No migration was needed**: `staff_users.username UNIQUE` already exists, and the module asserts the index definition rather than assuming it |

**Seven of seven, with two residuals and no `VERIFIED`.** Every row above is a test or an inventory artefact read in this
tree, run under `TestClient` against `amsdp_test`. **No criterion has been exercised against a running deployment**, and
criterion 4's *capability* half genuinely cannot be satisfied inside this slice.


## 4. What was found, and what was done about it

The slice began from a read-only inventory (`WPA-1`, 171 route definitions) that found twenty routes with no capability
plus a separate class of seven routes relying on documented intent. Every one is now closed, decided, or explicitly out of
scope:

| Finding | Severity | Rows | Disposition | Authority |
|---|---|---|---|---|
| `F-1` `org.create` held by a tenant administrator, `POST /orgs` unguarded | High | 22 | **Remediated** — the route decides on `platform.admin`; `org.create` removed from `org_admin` | `POB-29` |
| `F-2.3` ten open scheduling reads (incl. org-wide change requests, leave reasons) | High | 101–118 | **Remediated** — `schedule.read` granted to `receptionist`, the ten reads gated; `assistant` deliberately excluded | `WPA-1` §H.3 |
| `F-2.1` staff directory PII readable by any authenticated principal | Medium | 6 | **Remediated** — self-or-`staff.read`, decided before the lookup | `WPA-1` §F.2.1 |
| `F-2.4` branch reads open while `branch.read` was held by two roles | Medium | 27, 28 | **Remediated** — four grants and two gates in one change | `POB-30` |
| `F-2.2` dashboard aggregates ungated, by an undocumented design | Low | 135, 136 | **Decided `S`** — scope-decided, no capability introduced, recorded in `SCOPE_DECIDED_READS` | `POB-31` |
| `F-2.5` three config reads open while all seven writes were gated | Low | 37, 39, 41 | **Remediated** — `facility.read` declared; zero regression | `WPA-1` §F.2.5 |
| `F-2.6` two queue reads open while `queue.view` decided nothing | Low | 150, 155 | **Remediated** — `queue.view` declared; zero regression | `WPA-1` §F.2.6 |
| `F-5` seven `A-DOC` routes resting on documented intent | Low | 46, 49, 81, 82, 85, 87, 91 | **Five became `doctor.read`; two recorded** in `OPEN_BY_DECISION`. The `A-DOC` class is empty | `WPA-1` §F.5 |
| `F-3` `appointment.modify` covers seven distinct acts | Medium | 127–134, 142, 143 | **Open — structural.** A capability-granularity decision, not a missing gate | — |
| `F-4` namespace wildcards make future capabilities unwithholdable | Medium | several | **Open — structural** | — |
| `F-6` the body-organization pattern | Info | 4, 22, 26, 73, 80, 100, 122, 133 | **Open — informational**; validated at every use today | — |
| `F-1.2` "platform" defined three times, one of which authorizes | Info | — | **Open — structural** | — |

**The pattern worth carrying forward.** Three remediations (`F-2.3`, `F-5`, `F-2.4`) were the same trap in three
namespaces: the capability existed, the gate looked like a one-line change, and the matrix did not grant that capability to
the roles whose screens read the route. Each would have broken a working screen if shipped as a gate alone. `WPA-1`'s
estimate that "most of the remediation is one decision plus one grant" held — but only after the holder sets were **read**
rather than assumed, and in all three cases the inventory's own summary of who held the capability was incomplete
(`schedule.read` held only by `doctor`; `doctor.read` non-existent; `branch.read` held by two roles, not one).

## 5. The evidence ledger

Every figure below is a run that actually happened, on the environment named, from a command whose output was read rather
than assumed. Environment for all backend runs: Windows workstation → Ubuntu host `192.168.68.108:5433`, database
**`amsdp_test`**, role **`amsdp_test_runner`** (proven in-connection to be `NOSUPERUSER NOCREATEDB NOCREATEROLE`),
`AMSDP_TEST_MODE=destructive`, prepared by `_tools/amsdp_test_db_env.ps1`. `amsdp` and `amsdp_demo` were never a target.

| Date | Run | Result |
|---|---|---|
| 2026-12-11 | `GATE-TESTDB` least-privilege role created and proven in-connection | passed (probe output recorded in the `POB-29` record) |
| 2026-12-13 | `tests/test_vs01_tenant_authorization.py` (criterion 4, 5, 7) | 9 passed |
| 2026-12-13 | `tests/test_read_gate_declarations.py` (`F-2.5`, `F-2.6`) | 13 passed |
| 2026-12-13 | `tests/test_schedule_read_authorization.py` (`F-2.3`) | 36 passed |
| 2026-12-13 | `tests/test_org_create_authority.py` (`F-1`) | 18 passed |
| 2026-12-13 | `tests/test_staff_read_authorization.py` (`F-2.1`) | 28 passed |
| 2026-12-13 | `tests/test_doctor_read_authorization.py` (`F-5`) | 42 passed |
| 2026-12-13 | `tests/test_vs01_criterion3_forged_tenant_inputs.py` (criterion 3) | 34 passed |
| 2026-12-13 | `tests/test_branch_read_authorization.py` (`F-2.4`) | 47 passed |
| 2026-12-13 | `tests/test_dashboard_scope_classification.py` (`F-2.2`) | 24 passed |
| 2026-12-13 | Branch/policy regression (role coverage, organization, retirement, update-audit, dashboard scope) | 108 passed (77.36 s) |
| 2026-12-13 | `frontend && npm test` | **1052 tests: 1050 passed, 2 skipped, 0 failed** (5.43 s) |
| 2026-12-13 | `frontend && node --test tests/permissions-mirror.test.mjs` | 4 passed |
| 2026-12-13 | **Final backend combination, finished tree** (17 targets) | **484 passed, 0 failed** (240.92 s) |

**Runs that failed, and what they changed.** Eleven executions failed before the suites were right, and the report of each
is in the evidence report's §3.1–§3.3. Two were **substantive** — `doctor` held no `doctor.*` so `F-5` needed a grant it
claimed it did not, and `branch.read` was held by two roles where `F-2.4` said one — one was a **correction of the property
asserted** (a forged branch narrows rather than preserves), one was a **real test defect** (`V1-OPEN-5`'s unordered denial
read), and the rest were mechanical (quote normalisation in `ast.unparse`, a fixture keyed by role name, router-prefix
handling, a payload field that does not exist). **No existing expectation was weakened at any point**; the only edits to
pre-existing test files were additions that pin a decision that genuinely changed.


## 6. What is not claimed

This section exists because a completion report is read as a claim. Each line below is something a reader might assume and
should not.

**Evidence levels.** `IMPLEMENTED` — yes: every change named in §4 is in this tree and reachable. `TESTED` — yes, with the
figures in §5. **`VERIFIED` — no**: no authenticated request was made against a deployed instance, no browser was driven,
no screenshot or live transcript exists. **`ACCEPTED` — no**, and this report cannot grant it.

**Refusals, itemised.**

1. **No deployment.** Nothing in this slice was deployed to the Ubuntu host. `.clinerules` §15 authorises routine deployment
   and it was not needed: the deliverable is a server-side authorization change whose evidence is a test run, not a screen.
   Deploying it would not convert `TESTED` into `VERIFIED` without a browser run, which `GATE-PROTECTED-FE` still lacks.
2. **No migration, seed, reset or data change.** None was required: criterion 7's constraint already existed.
   `alembic_version` was not read this cycle, so this report makes **no statement about the schema revision**.
3. **The `seed`-mode modules were not run**, and no full-suite sweep is claimed. The suite's safety harness forbids mixing
   `destructive` and `seed` modes in one process; the combination in §5 is the VS-01-relevant set, not the whole backend.
4. **Criterion 3's write bodies are not covered by its module.** The criterion-3 suite asserts the property on reads; a
   forged value in a write body is covered by the per-service suites and the denial-audit suite.
5. **Criterion 4 is proved as a safety property only.** Organisation *switching* has no membership model to implement until
   `VS-04` (`V1-OPEN-3`).
6. **`V1-OPEN-1` remains open and unchanged.** The principal's **role** is read from the token claim, so a role change does
   not take effect until the token expires; only account status is re-read per request. It is pinned by a test and not
   changed, because changing it alters the token-claims contract and needs an architecture ruling.
7. **`F-3`, `F-4`, `F-6`, `F-1.2` remain open.** `A!` reaching zero does not close them: they are design decisions about
   granularity, wildcards, body-supplied organisation and the definition of "platform". Two of them (`F-4`, `F-1.2`) would
   change how the matrix behaves if resolved, which is why they were not folded into a remediation.
8. **`branch_admin` still cannot read its own organisation** (`org.read`). `WPA-1` §E.4 recorded this; closing the branch
   reads did not hide it, and this slice did not fix it.
9. **The frontend claim is a mirror assertion, not a rendered page.** `permissions-mirror.test.mjs` proves the JS mirror
   agrees with the Python matrix; it does not prove a navigation entry looks right in a browser.

## 7. Defects this slice found in its own record-keeping

Recorded because a report that only lists successes is not evidence.

1. **`WPA-1`'s holder summaries were incomplete three times.** "`schedule.read` is held only by `doctor`" (true), "the three
   wildcard-holding roles satisfy `doctor.read` automatically" (false for three of six), "`branch.read` is held only by
   `branch_admin`" (false — `super_admin` holds it). Each was caught by writing the test before trusting the summary.
2. **The Docs Index has no current-document row for the VS-01 evidence report.** It is registered only through Revisions
   179–182. Revision 181 recorded the gap deliberately rather than inventing a summary of a 600-line document; it remains
   visible for the owner to accept or have filled.
3. **`F-2.2`'s reasoning was right and its classification was the owner's to make.** The inventory declined to decide, which
   cost a cycle but was correct: the outcome (`S`) needed a Product Owner statement, not an agent's inference.
4. **A test in `test_operating_branch_guard.py` was flaky for a real reason** — an unordered read of the audit table with
   `rows[-1]` — diagnosed, fixed and recorded as a test defect rather than dismissed as noise (`V1-OPEN-5`).


## 8. Publication record

The Product Owner authorised development-branch commits and pushes on 2026-12-13 (§4 of the instruction), with the rules
this cycle followed: inspect the whole tree, group by task, never stage indiscriminately, never rewrite history, check for
secrets before staging, run the tests, record the SHAs.

| Commit | Scope | Contents |
|---|---|---|
| `e15e302` | **`feat(authz)`** — the slice's code | `common/{auth,permissions}.py`; `organization/main.py` and the three config modules; `identity/routes.py`; `doctor/{main,profile}.py`; `scheduling/{main,sessions,blocks,requests}.py`; `queuing/main.py`; nine new test modules and three extended ones. Published as **one import-closed layer** because every package writes into `permissions.py`; the packages it contains are enumerated in its message (`.clinerules` §14.2's stated deviation) |
| `9991fdc` | **`test(harness)`** — `GATE-TESTDB` tooling | `_tools/amsdp_test_db_env.ps1` defaults to the least-privilege role and proves the target in-connection |
| `05a27a0` | **`feat(frontend)`** — the mirror and the nav | `lib/auth.js` (the three grants), `components/AppShell.js` (nav follows the gates; and a locale subscription, named in the message as an unrelated change in the same file), `pages/facilities.js`, two test modules |
| `65fc68e` | **`feat(frontend)`** — public site | The public pages, layout, bilingual content, configuration, styles and test; `/` redirects to `/login`; no credential value anywhere |
| *(this document's commit)* | **`docs(vs-01)`** | The two decision records (`POB-30`, `POB-31`), the VS-01 evidence report amendments (§1C, §3.3, §5, §6, §7.4, §8.3, §9, §10.2), the `WPA-1` status update, Docs Index Revision 182 and this report |

**The working tree was reconciled rather than swept.** Before these commits the tree carried accumulated uncommitted work
from earlier cycles, all of it Cline-produced: the architecture V1.2–V1.3.3 document chain, the `po-recovery` reports, the
owner-decision baselines, a public-website feature and the VS-01 material. It was grouped by subject into separate commits
instead of being committed as one undifferentiated change, and **nothing was discarded, reset or overwritten** — no
destructive Git command was used at any point. **Not committed, on purpose:** `_tools/wpa1_routes.tsv`, a generated extract
used to build the route inventory — a scratch artefact, not evidence; the inventory in `WPA-1` is the record.

## 9. What acceptance would mean

`ACCEPTED` is the Product Owner's word, and the instruction of 2026-12-13 makes it the precondition for `VS-02`. If the
Product Owner accepts this slice, the following is what is being accepted — stated so that acceptance is a decision about
something specific rather than a general approval:

1. **Seven of seven criteria met**, with the two residual statements in §3 (criterion 3 reads-only; criterion 4 safety-only)
   and the nine refusals in §6 accepted as the honest boundary of the evidence.
2. **The twenty `A!` rows closed and the seven `A-DOC` rows decided**, on the authorities in §4 — including the two Product
   Owner decisions recorded as `POB-30` and `POB-31`.
3. **Three roles' capabilities widened by reads only** (`branch.read` for four roles, `doctor.read` for three,
   `schedule.read` for one). No write capability was added, removed or moved, except `org.create` leaving `org_admin`
   (`POB-29`).
4. **No verification accompanies this**, and none is implied. A follow-up deployment with a browser pass over the changed
   screens — `/branches`, `/appointments`, `/schedules`, `/facilities` and the dashboard — would be the first `VERIFIED`
   evidence this slice could have, and it needs `GATE-PROTECTED-FE`'s browser access.

**If the Product Owner does not accept**, the open items in §6 are the work list, and `VS-02` should not begin: this report
does not treat silence as approval, and the delegation loop stops here.


## 10. Governance and skill compliance

- **Applicable governance, per `.clinerules` §4's routing table:** authentication and RBAC (`saas-auth-and-authorisation.md`
  as adapted, Business Rules §7–8, `backend/common/permissions.py`); multi-tenant data (`saas-multitenant-data.md`,
  `common/auth.py` scope checks); backend API endpoints (`saas-application-security.md` as adapted, Business Rules Parts
  II–X); database-adjacent test execution (§13.5); documentation placement and indexing (§11, §12).
- **Skills: none installed** in this workspace — verified, not assumed (`.clinerules` §5). No skill is claimed anywhere in
  this slice; where a skill slot exists it was filled by the governance documents above, which is what §4 requires.
- **Non-negotiables honoured, with where to check:** the principal is derived from the token, never from the request body
  (`common/auth.py`); a foreign tenant is a non-disclosing `404` and never a `403` (asserted per module); denials are
  recorded and the rows are read back (`test_denial_audit.py`, `test_branch_read_authorization.py`); `organization_id`
  remains the single tenant key; the audit trail was never deleted, truncated or rewritten; no secret, credential or
  connection string appears in any report, commit message or committed file; no schema change was made, so no ad-hoc
  migration could exist.
- **Documents consulted this cycle:** `docs/governance/AMSDP_Docs_Index_V1.0.md`; `docs/plan/
  AMSDP_Numbered_Vertical_Slice_Task_List_V1.0.md` §6; `WPA-1` (§E.2, §E.4, §F, §G, §H); the VS-01 evidence report
  (§1–§10); `POB-29` as the record format this cycle followed; the Business Rules §7–8 and §8.5; and the code itself,
  named in the evidence report §10.2.
- **Where every artefact lives:** decision records in `docs/decisions/`; evidence in
  `docs/implementation/AMSDP_VS-01_Authorization_Evidence_and_Status_Report_V1.0.md`; the inventory in
  `docs/implementation/AMSDP_WPA-1_Route_and_Capability_Inventory_and_Completion_Report_V1.0.md`; registration in
  `docs/governance/AMSDP_Docs_Index_V1.0.md` Revision 182. This report was written to `docs/implementation/` because it is
  a milestone report (`.clinerules` §11); no document was moved, renamed, overwritten or deleted in the course of it.

---

**Bottom line, for the Product Owner.** `VS-01` meets its seven criteria on evidence that exists in this tree and was
executed. It is not verified and not accepted. The next act is the Product Owner's: accept the slice, and `VS-02`
(organisation profile, organisation types and the facility hierarchy) may begin; or name what must change first, and the
delegation loop will do that instead. **`VS-02` has not been started, and will not be started without that word.**

