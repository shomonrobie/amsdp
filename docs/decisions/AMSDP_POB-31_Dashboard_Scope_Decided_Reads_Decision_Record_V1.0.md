# AMSDP — PO Decision `POB-31`: The Dashboard Aggregates Are Intentionally Role-Scoped (`S`), With No New Capability

**Status:** `RECORDED · IMPLEMENTED (classification as data + regression tests) · TESTED (2026-12-13) · NOT VERIFIED live · NOT ACCEPTED`
**Decision date:** 2026-12-13
**Recorded:** 2026-12-13
**Authority:** Product Owner instruction of 2026-12-13 to the AI delegation loop `AMSDP-AI-DELEGATION-LOOP-001` ("PO APPROVAL: F-2.4 AND F-2.2 + CONTINUOUS IMPLEMENTATION AUTHORIZATION"), §2
**Closes:** `WPA-1` finding **`F-2.2`** (Low) — "the dashboard aggregates are readable by every role, by an undocumented design", `docs/implementation/AMSDP_WPA-1_Route_and_Capability_Inventory_and_Completion_Report_V1.0.md` §F.2.2, routes 135 and 136
**Register position:** the next valid identifier after `POB-30` (this session). No earlier identifier is reused and no historical decision is amended.
**Owner of this document:** the AI delegation loop, as a *recording* of the Product Owner's decision. The decision is the Product Owner's; the reasoning and the evidence below are the agent's.

---

## 1. The decision, as issued

> **2. F-2.2 — Dashboard reads**
>
> - Classify the identified dashboard reads as intentionally role-scoped (`S`).
> - Do not introduce a new capability solely for these dashboard reads.
> - Preserve tenant and operational scope restrictions.
> - Document the rationale and add or update relevant regression tests.

This is option (a) of the two `WPA-1` §F.2.2 set out, taken explicitly and for the reason that section gave: *"if the owner confirms 'the dashboard is deliberately ungated and scope-decided', rows 135–136 move from `A!` to `S`."* The inventory refused to take that decision for the owner; the owner has now taken it.

## 2. What this decision settles

1. **The classification.** `GET /api/v1/dashboard/today` (row 135) and `GET /api/v1/dashboard/period` (row 136) are **`S` — intentionally role-scoped**, not missing gates. Both leave the `A!` set.
2. **No capability is invented.** There is no `dashboard.read`, no `dashboard.view`, and no `dashboard.*` namespace in the matrix, and a test asserts that across every role — so a later cycle cannot quietly add one and call it the fix.
3. **The scope restrictions stay exactly as they are.** `_scoped_branch` and `_doctor_ids` are both applied by both handlers, and the tests assert the behaviour rather than the docstring: an organization-wide role sees the organization, a branch-scoped role is narrowed to its branch **even when it names none**, a foreign branch is the non-disclosing `404`, and an unassigned doctor/assistant fails closed.
4. **The reasoning is now data, not prose.** `common.permissions.SCOPE_DECIDED_READS` records both routes with their reason, beside the existing `OPEN_BY_DECISION`. A reviewer looking in the matrix — the place `F-2.2` said they would look — now finds the decision there.

## 3. What it does *not* settle

- **It does not bless an ungated dashboard in general.** The classification is scoped to the two aggregate reads that carry a token-derived scope. `GET /api/v1/dashboard/audit` in the same module is capability-gated on `audit.read` and stays that way; a test pins the contrast, so "the dashboard module just does not use capabilities" is not an available reading.
- **`F-3`, `F-4`, `F-6`, `F-1.2`** — untouched, still structural and open.
- **BR §7.4/§7.5 themselves** are unchanged; this record confirms that the code implements them on these two routes.
- **No data, deployment or configuration change** of any kind, and no other route's classification.

## 4. The finding, and the argument that was answered

`WPA-1` §F.2.2 recorded that the two aggregates depended on `get_current_user` and enforced **scope instead of capability**: `_scoped_branch` (`dashboard.py:80–97`) confines a branch-scoped caller to their branch; `_doctor_ids` (`:100–115`) confines a doctor to their own day and an assistant to the day of their assigned doctor(s), with an unassigned clinical caller failing closed. The docstring cited BR §7.4 and §7.5.

The finding's objection was not that the behaviour was wrong. It was that **the decision lived in a docstring**, and that the inventory could not treat a docstring as the capability layer without also having to reclassify the announcement-configuration rows. It therefore left two readings open and named the counter-argument rather than hiding it.

The Product Owner's answer settles it in favour of the design, and the test module adds the piece the docstring could not supply:

| Question | Answer now recorded |
|---|---|
| Who may ask? | Every role — and that is the decision, so a permission check would be a check that can never refuse anyone |
| What may the answer contain? | Only the caller's own scope, derived from the token: branch, doctor or assignment |
| Where is that enforced? | `appointment/appt_filters.scoped_branch_id` and `dashboard._doctor_ids`, applied by both handlers |
| Where is the decision written? | `common.permissions.SCOPE_DECIDED_READS` (code) and this record (prose) |

## 5. What was changed

### 5.1 `backend/common/permissions.py` — the classification as data

A new constant beside `OPEN_BY_DECISION`, with the reason inline:

```python
SCOPE_DECIDED_READS: dict[str, str] = {
    "/api/v1/dashboard/today":
        "day figures, confined by the token's branch and doctor scope "
        "(WPA-1 row 135; BR 7.4-7.5, POB-31)",
    "/api/v1/dashboard/period":
        "the same confinement for a date range (WPA-1 row 136; POB-31)",
}
```

**Nothing else in the matrix changed for this decision.** No grant, no removal, no rename — which is the "do not introduce a new capability" instruction, expressed so a reviewer can see it.

### 5.2 No production route changed

Both handlers already applied both scope helpers; neither was rewritten. The registered classification is the deliverable, and the tests are what turn it from an assertion into a pinned property.

### 5.3 `backend/tests/test_dashboard_scope_classification.py` — new, 24 tests

| Group | Assertion |
|---|---|
| Classification | `SCOPE_DECIDED_READS` is exactly the two routes, and every entry states a reason naming `WPA-1` |
| No invented capability | for every role in the matrix, `dashboard.read`, `dashboard.view` and `dashboard.*` are all refused, and no capability in any role's list starts with `dashboard.` |
| Mechanism (`ast`) | the module has exactly three GETs; the two classified ones declare `Depends(get_current_user)` and nothing else; each applies `_scoped_branch(` **and** `_doctor_ids(`; the third (`/audit`) is gated on `audit.read` |
| Behaviour — organization-wide | `org_admin` gets `scope: "organization"`, no scoped branch, `doctor_scope: null`; `/period` answers `org_admin` |
| Behaviour — narrowed | a branch-scoped receptionist naming no branch is answered for **its own** branch (`scope: "branch"`, `scoped_branch_id == BRANCH`); a `branch_admin` likewise |
| Behaviour — tenant boundary | a foreign branch is `404` on both reads; a *sibling* branch is `404` for the branch-scoped receptionist on both reads, and `200` for the tenant administrator naming it |
| Behaviour — fail closed | an unassigned doctor and an unassigned assistant are `403` whose detail is the **scope** message (`doctor scope required`), not a permission message |

**Two corrections were made while writing it, and both are stated because they change what the module claims.**

1. `/period` publishes figures, not a scope label — it has no `scope` or `scoped_branch_id` field. The first draft asserted them and failed. The narrowing is therefore proved on `/period` by the *refusals* (a sibling branch and a foreign branch are `404`) plus the structural assertion that both handlers call both helpers, rather than by a field the payload does not carry.
2. The module has **three** GETs, not two: `/audit` is capability-gated on `audit.read`. That is now asserted as the contrast, which makes the classification stronger: the two ungated reads are deliberate in a module that does use capabilities.

## 6. Evidence

Environment identical to `POB-30` §6: `amsdp_test` on the Ubuntu host, `amsdp_test_runner`, `AMSDP_TEST_MODE=destructive`, never `amsdp`.

| Run | Result |
|---|---|
| `pytest tests/test_dashboard_scope_classification.py -q` | **24 passed, 0 failed** |
| The same module together with the new `F-2.4` module | **71 passed, 0 failed** (11.85 s) |
| `test_dashboard_org_scope.py` (the pre-existing dashboard scope suite, 14-month-old expectations untouched) | **passed** inside **108 passed, 0 failed** (77.36 s) |
| Frontend suite (`npm test`) — no frontend file was touched by this decision | **1052 tests: 1050 passed, 2 skipped, 0 failed** |
| **Final backend combination on the finished tree** | **484 passed, 0 failed** (240.92 s) |

## 7. Consequences, and what is left behind on purpose

- **`A!` is empty for these two rows, and `S` grows by exactly two.** The `WPA-1` by-design total moves from 9 to 11 — the figure §F.2.2 predicted for this outcome.
- **No behaviour changed**, so there is no regression to hunt: the risk of this decision is a *documentation* risk (a future reader re-flagging the pair), which is why it is encoded in the matrix and pinned by a test rather than written only in prose.
- **The dashboard is still not a place to read what you may not see.** The scope helpers are asserted structurally *and* behaviourally, so dropping one is a test failure rather than a silent widening.
- **Not `VERIFIED`.** No deployed dashboard was opened; the assertions are `TestClient` answers against the test database.

## 8. What this record does not authorise

No database act, no deployment, no capability change, and no reclassification of any other route. A classification recorded here is not a precedent a later cycle may extend without its own decision: the constant is exact-set-pinned precisely so that extending it is a visible act.


## 9. Open items

| Item | State |
|---|---|
| `F-2.4` | decided the same day, `POB-30` — recorded separately |
| The `A!` set | **empty as of 2026-12-13**: 20 → 5 → 4 → **0**. Every one of the twenty rows `WPA-1` §F.7 named is now either capability-gated or a recorded decision |
| `F-3`, `F-4`, `F-6`, `F-1.2` | open, structural — these are design questions, not missing gates, and `A!` reaching zero does not close them |
| `GATE-PROTECTED-FE` | still unmet — no browser evidence accompanies this classification |
| The dashboard's `/audit` read | capability-gated on `audit.read` today; **not** part of this classification and not changed |

## 10. Governance and skill compliance

- **Applicable governance (`.clinerules` §4):** dashboard/analytics (`saas-frontend-ux.md` + `saas-observability.md` as adapted, dashboard aggregate endpoints, Business Rules §8); backend API/service endpoints; multi-tenant data (`saas-multitenant-data.md`); the evidence standard of §7.
- **Skills:** **none installed** (`.clinerules` §5, verified). None claimed.
- **Non-negotiables honoured:** tenant and role scope are derived from the token; a foreign branch is a non-disclosing `404`; nothing in this record claims a runtime check it did not run; no secret appears in it.
- **`WPA-1` `F-2.2` row, the `A!`/`S` totals and Docs Index Revision 182** are updated in the same cycle.
- **Level reached:** `IMPLEMENTED` and `TESTED`. **Not `VERIFIED`**, **not `ACCEPTED`**.

