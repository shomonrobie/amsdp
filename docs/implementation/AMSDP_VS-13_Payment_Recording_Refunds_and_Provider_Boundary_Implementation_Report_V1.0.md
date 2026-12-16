# AMSDP — `VS-13` Payment Recording, Refunds, Reconciliation and Provider Boundary — Implementation Report V1.0

**Date written:** 16 December 2026
**Branch:** `hackathon-mvp`
**Authority:** Product Owner standing authorisation `AMSDP-PO-STANDING-VS05-16-AUTH-01`; Task List §6 VS-13 (P1–P13)
**Status:** `VS-13` **`IMPLEMENTED · TESTED — READY FOR PO REVIEW`**; **not `VERIFIED`**, **not `ACCEPTED`**
**Scope note:** `GATE-PAY` and `GATE-CRED` are **unpassed** — no payment provider is selected and no credential
exists. Per VS-13 §P5/§P6 the deliverable is therefore *the provider-neutral boundary, the append-only money
trail, the "no provider" path and the reconciliation view that never invents a settlement*. No vendor is named
anywhere in the code, no online capture route is mounted, and no card, CVV or PIN field exists in any schema.

---

## 1. What was delivered

### 1.1 The provider-neutral boundary — `backend/common/payments/providers.py` (new)

One contract — `PaymentProvider` with `create_charge(...) -> ChargeResult` and
`refund(...) -> ChargeResult` — and an **empty adapter registry**. That emptiness is the design:

| Surface | Ships | Behaviour in this build |
|---|---|---|
| `provider_status()` | yes | `available: False`, `reason: "payment_provider_not_selected"`, `registered_providers: []`, `cash.available: True`, `online.available: False`, `currency: "BDT"` |
| `registered_providers()` | yes | `()` — no adapter is registered |
| `online_payment_available()` | yes | `False` in every environment; it is what decides whether the online capture route exists **at all** |
| `get_provider(name)` | yes | raises `PaymentProviderUnavailable` — the slot is stated, not guessed |
| `CURRENCY` / `METHODS` | yes | `"BDT"`; `("cash", "online")` |

The status answer is non-disclosing and carries no credential: it names the *state* ("no provider selected")
rather than a vendor or an environment variable. Selecting a provider is a Product Owner act (`GATE-PAY`,
`POB-15`); when one is chosen, one adapter class is registered here and the capture record shape does not
change — `payments.provider` and `payments.provider_reference` already exist and are NULL for cash.

### 1.2 The append-only ledger — `backend/common/payments/ledger.py` (extended)

Two rules decide every function in this module:

1. **Nothing is overwritten.** A capture is a row in `payments`; a refund or a reversal is a *new* row in
   `payment_refunds` pointing at it. No code path updates a `payments` row — not a refund, not a
   reconciliation — so recorded / refunded / net is always re-derivable from the constituent rows.
2. **Money is an integer.** `amount_minor` is a positive `int` in an `Integer` column with a `CHECK … > 0`;
   `validate_amount()` refuses a bool, a float, a string, zero and every negative number.

| Function | Does |
|---|---|
| `record_capture(...)` | validate → idempotency read → insert (SAVEPOINT) → audit `payment.recorded`; returns `(payment, created)` |
| `append_refund(...)` | lock the capture row (`FOR UPDATE`), idempotency read, `amount ≤ recorded − already refunded`, insert a `refund`/`reversal` row, audit `payment.refunded`; returns `(refund, created)` |
| `totals_for(...)` · `appointment_ledger(...)` · `payment_ledger(...)` · `organisation_totals(...)` | the sums and the reads, always from the rows themselves |
| `settlement_references(...)` | what a provider has reported as settled — `references: 0`, `settled_minor: 0`, `available: False` while no provider exists |

**Idempotency is a database fact, not a hope.** `uq_payment_org_idempotency` and `uq_refund_org_idempotency`
are unique on `(organization_id, idempotency_key)`. A replay of the same key **and the same payload** returns
the existing row with `created=False` and writes no second audit event. The same key with a **different**
payload raises `IdempotencyConflict` → `409 IDEMPOTENCY_CONFLICT`, and nothing is recorded. When two requests
race on one key, `_insert_first_wins()` runs the insert inside a `SAVEPOINT`; the loser re-reads the winner and
answers the same replay the sequential path would — never a 500 and never a second payment.

**Refusals are recorded, never swallowed.** An `online` capture with no provider writes
`payment.refused` (`reason: online_payment_unavailable`) and records **no** payment row. A refund beyond the
remainder writes `payment.refused` (`reason: refund_exceeds_payment`, with `requested_minor` and
`remaining_minor`) and appends **no** refund row. The route commits that refusal audit before answering — the
refusal is the only thing written.

### 1.3 The payment routes — `backend/appointment/payments.py` (new), registered in `appointment/main.py`

Registered after the VS-09 self-booking router (`backend/appointment/main.py`, lines 155–162) with the same
relative-then-absolute import guard the other routers use. **No new capability**: every gate is an existing one.

| Endpoint | Gate (existing capability) | Behaviour |
|---|---|---|
| `GET /api/v1/payments/provider-status` | `appointment.read` | the honest status above, plus `online_capture_route_mounted: False` |
| `POST /api/v1/appointments/{id}/payments` | `appointment.modify` | record a capture; `201` created, `200` replay (`created: false`), `503 ONLINE_PAYMENT_UNAVAILABLE`, `409 IDEMPOTENCY_CONFLICT`, `422` on a bad amount or an unknown field |
| `GET /api/v1/appointments/{id}/payments` | `appointment.read` | payments, refunds and totals for one appointment |
| `POST /api/v1/payments/{id}/refunds` | `appointment.modify` | append a refund or reversal; `201` / `200` replay / `409 REFUND_EXCEEDS_PAYMENT` / `422 INVALID_REFUND_KIND` |
| `GET /api/v1/payments/reconciliation` | `org.manage` | organisation recorded / refunded / net, and `reconciliation.available: false` with the reason |
| `GET /api/v1/payments/{id}` | `appointment.read` | one payment, its refunds and its totals |

**Scope fails closed and non-disclosing.** The organisation comes from the token, never from the request. A
branch-scoped caller may only reach the branch in its token (`branch_accessible`). A payment or appointment in
another tenant **or another branch** answers the same `404 not found` an unknown id gets — never `403`, so the
route never confirms that a record exists elsewhere. The reconciliation route is registered **before**
`/payments/{payment_id}` so the literal path is not read as a payment identifier.

**No card field can reach the code.** Both request models declare `model_config = ConfigDict(extra="forbid")`,
so `card_number`, `card_expiry`, `cvv`, `pin` or a mobile-financial-service PIN in a request is a `422` raised by
the schema before the ledger is called — and no such column exists in the database.

### 1.4 Schema and test support

- `backend/common/models.py` — `Payment` (`payments`), `PaymentRefund` (`payment_refunds`), and
  `PaymentReconciliationRef` (`payment_reconciliation_refs`), with `ck_payment_amount_positive`,
  `ck_payment_currency_bdt`, `ck_payment_method`, `ck_refund_amount_positive`, `ck_refund_kind`,
  `ck_reconciliation_settled_non_negative`, the two idempotency unique keys, the receipt-number unique key and
  the organisation/created-at, appointment, payment and branch indexes. No card column, no `updated_at`, no
  `deleted_at` — append-only by shape.
- `backend/alembic/versions/a7c4f1e93b58_add_payments_and_refunds.py` — **new**, forward-only, idempotent
  (`has_table` guards per table, index creation guarded by an index-name read on a fresh inspector),
  `down_revision = "f4b2d8e6a1c9"` (VS-12).
- `backend/tests/amsdp_test_support.py` — `purge_org` deletes the organisation's
  `payment_reconciliation_refs`, `payment_refunds` and `payments` **before** the appointments and patients they
  reference (the FKs would otherwise refuse the delete), and still preserves `audit_events`.
- `backend/tests/test_announcement_delivery_reference_contract.py` (`EXPECTED_HEADS`) and
  `backend/tests/test_schedule_request_contract.py` — Alembic head pins moved to `a7c4f1e93b58`.
- `backend/tests/test_vs13_payments.py` — **new**, 21 test functions / **27 tests**.

---

## 2. Acceptance criteria — evidence

All 27 tests live in `backend/tests/test_vs13_payments.py`; §5 records the run.

| # | Criterion | Evidence (test → what it proves) |
|---|---|---|
| 1 | A capture is recorded once; a replay is not a second payment; a changed payload under the same key is a conflict | `test_a_cash_capture_is_recorded_once_and_reads_back`, `test_same_key_same_payload_replays_without_a_second_row` (200, `created: false`, one row, one audit), `test_same_key_different_payload_conflicts_and_records_nothing` (409, row count unchanged, also across appointments), `test_concurrent_replays_of_one_key_record_exactly_one_payment` (4 threads → one `201`, rest `200`, one row, one audit) |
| 2 | Refunds are appended, never applied by update, and may not exceed the remainder | `test_a_refund_is_appended_and_the_capture_row_is_untouched` (capture row unchanged before/after), `test_refund_may_not_exceed_the_remaining_amount` (409 + `payment.refused` audit + no refund row; partial refunds that exactly exhaust, then 1 poisha more refused) |
| 3 | A refund/reversal replay is idempotent; an unknown kind is refused | `test_a_refund_replay_is_idempotent_and_a_changed_payload_conflicts`, `test_a_reversal_is_appended_as_its_own_row_and_unknown_kinds_refused` (`422 INVALID_REFUND_KIND`) |
| 4 | With no provider, online payment is explicitly unavailable and records nothing | `test_provider_status_reports_no_provider_and_no_online_route`, `test_online_capture_is_refused_audited_and_records_nothing` (`503 ONLINE_PAYMENT_UNAVAILABLE`, `payment.refused` audit, zero payment rows), `test_no_other_online_capture_route_exists` (the five payment paths and no online charge route in the schema) |
| 5 | Money is an integer number of minor units | `test_amount_must_be_a_positive_integer_in_minor_units` (7 values: `0`, `-1`, `50000.5`, `50000.0`, `"50000"`, `true`, `null` → `422`, nothing recorded), `test_the_database_refuses_a_non_positive_amount_and_a_duplicate_key` (raw SQL `amount_minor = 0` refused by the CHECK; a duplicate idempotency key refused by the unique key) |
| 6 | No card, CVV or PIN field is accepted, stored or returned | `test_card_cvv_and_pin_fields_are_refused_before_the_ledger` (`extra="forbid"` → 422 on capture and refund; audit payloads scanned for the values), `test_the_money_tables_have_no_card_column_and_no_update_column`, `test_no_secret_or_card_word_appears_in_a_payment_response` |
| 7 | Totals are re-derived from the rows; reconciliation never invents a settlement | `test_a_cash_capture_is_recorded_once_and_reads_back` (ledger totals), `test_reconciliation_reports_totals_and_no_settlement` (`recorded 50000 / refunded 5000 / net 45000`; `reconciliation.available: false`, `reason: payment_provider_not_selected`, `settled_minor: 0`, `references: 0`) |
| 8 | Authorisation uses existing capabilities; scope fails closed with 404 | `test_recording_needs_appointment_modify_and_reconciliation_needs_org_manage` (401 without a token; doctor 403 on capture and reconciliation; receptionist 403 on reconciliation; doctor 200 on the ledger via `appointment.read`), `test_another_tenant_or_another_branch_is_a_non_disclosing_404`, `test_a_refund_for_an_unknown_payment_is_a_non_disclosing_404` |
| 9 | The migration is applied and the database itself enforces the rules | `test_the_migration_is_applied_and_the_database_enforces_the_checks` (Alembic revision read as `a7c4f1e93b58`; three tables present; five named CHECK constraints present) |

---

## 3. Migration (`GATE-MIG` on `amsdp_test` only)

`alembic upgrade head` (`f4b2d8e6a1c9 -> a7c4f1e93b58`) was run against the dedicated test database through
`_tools/amsdp_test_db_env.ps1 -DbUser amsdp -Migrate`, the documented fallback, because `amsdp_test_runner`
holds DML only and this step is DDL. The script's own least-privilege probe then refuses the privileged role
(exit 3) **after** the migration has completed — that refusal is the probe working as designed, not a failure.

Read back afterwards:

| Target | Role | Alembic revision | `payment*` tables |
|---|---|---|---|
| `amsdp_test` | `amsdp_test_runner` | `a7c4f1e93b58` | 3 |
| `amsdp` (development/demo of record) | read only, `docker compose exec -T db psql` | `d1a4c7e92b38` (unchanged) | 0 |

`amsdp` was **not** migrated, seeded or otherwise touched: it is still at its pre-VS-08 revision and carries no
payment table. Deploying this change would need a separately approved migration under `.clinerules` §15.3.

---

## 4. Files changed

| File | State |
|---|---|
| `backend/common/payments/providers.py` | new — the provider boundary, empty registry, honest status |
| `backend/common/payments/ledger.py` | new/extended — capture, refund, idempotency, totals, reconciliation reads |
| `backend/common/payments/__init__.py` | new — the package surface |
| `backend/common/models.py` | `Payment`, `PaymentRefund`, `PaymentReconciliationRef` |
| `backend/alembic/versions/a7c4f1e93b58_add_payments_and_refunds.py` | new — forward-only, idempotent |
| `backend/appointment/payments.py` | new — the six payment routes |
| `backend/appointment/main.py` | registers the payments router (lines 155–162) |
| `backend/tests/amsdp_test_support.py` | `purge_org` removes payment rows before appointments/patients |
| `backend/tests/test_vs13_payments.py` | new — 27 tests |
| `backend/tests/test_schedule_request_contract.py` | Alembic head pin → `a7c4f1e93b58` |
| `backend/tests/test_announcement_delivery_reference_contract.py` | `EXPECTED_HEADS` → `a7c4f1e93b58` |
| `docs/implementation/AMSDP_VS-13_..._Report_V1.0.md` | this report |
| `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` | §152 (implementation), §153 (publication) |
| `docs/governance/AMSDP_Docs_Index_V1.0.md` | `implementation/` row, Revision 202 |

No frontend file, no message template, no credential and no other service was changed.

---

## 5. Tests and results (this session, 16 December 2026, `amsdp_test`, `amsdp_test_runner`)

Every run below used `_tools/amsdp_test_db_env.ps1 -Verify`, which prints
`connected database = amsdp_test; role = amsdp_test_runner; alembic revision = a7c4f1e93b58` before the first
test, so the target is proven rather than assumed.

| Run | Command (from `backend/`) | Result |
|---|---|---|
| VS-13 suite | `python -m pytest -q tests/test_vs13_payments.py --tb=short` | **27 passed** in 76.51 s |
| Contracts | the eight `*contract*.py` modules (`appointment_branch_scope`, `attendance_cancellation`, `denial_audit`, `overbooking`, `purge_org`, `queue_priority`, `schedule_request`, `announcement_delivery_reference`) | **236 passed** in 2.90 s |
| Full non-destructive | `python -m pytest -q tests -m "not seed" --tb=line` | **95 failed, 1,867 passed, 16 deselected** in 1009.54 s |
| Seed selection | `AMSDP_TEST_MODE=seed` then `python -m pytest -q tests -m seed --tb=line` | **16 passed, 1,962 deselected** in 26.24 s |
| Destructive selection | `python -m pytest -q tests -m destructive --collect-only -q` | **0 selected** (exit 5, no tests collected) |

**The 95 failures are the pre-existing set, not this slice.** The `FAILED` node-id list from this run
(`var/vs13_failed.txt`) was compared to the VS-11 baseline list
(`var/vs11_backend_nondestructive_final.txt` → `var/vs11_failed_for_cmp.txt`): **95 = 95, `Compare-Object`
returns no difference — IDENTICAL FAILED SET**. The pass count rose from 1,840 to 1,867, i.e. by **exactly the
27 tests added here**.

**What was not run.** Browser / end-to-end runs and the frontend test suite (no frontend file changed),
deployment, and anything against `amsdp` or `amsdp_demo`. No live API call was made against a running service.

**Test files changed.** `backend/tests/test_vs13_payments.py` (new, 27 tests); `backend/tests/amsdp_test_support.py`
(`purge_org` + imports); `backend/tests/test_schedule_request_contract.py` and
`backend/tests/test_announcement_delivery_reference_contract.py` (Alembic head pins).

---

## 6. Frontend, localisation, mobile

No frontend change was made. Payment screens are **not built** (`VS-13-OPEN-02`): the protected frontend work
is gated on `GATE-PROTECTED-FE`, which is unpassed, and on the owner-authored `AppShell.js`. The API answers
machine-readable reason codes (`payment_provider_not_selected`, `ONLINE_PAYMENT_UNAVAILABLE`,
`IDEMPOTENCY_CONFLICT`, `REFUND_EXCEEDS_PAYMENT`) so a screen can say plainly that no provider is configured
rather than offering a control that cannot work. Nothing here is mobile-specific; the routes are JSON over the
same authenticated API the other services use.

---

## 7. Governance and Skill Compliance (`.clinerules` §6)

**Applicable governance documents (`.clinerules` §4 routing).**

| Domain | Document | How it was followed |
|---|---|---|
| Backend API / service endpoints | `saas-application-security.md` (adapted), Business Rules Parts II–X | six routes gated on existing capabilities; organisation from the token; refusal codes and audited denials |
| Authentication, RBAC | `saas-auth-and-authorisation.md` (adapted), Business Rules §7–§8, `common/permissions.py` | **no new capability**; `require_permission` for `appointment.modify`, `appointment.read`, `org.manage`; the permission matrix is untouched |
| Multi-tenant data, org/branch isolation | `saas-multitenant-data.md` (adapted), Business Rules §4–§6, `common/auth.py` | every query filtered by `auth.organization_id`; `branch_accessible` on the row's branch; cross-tenant/cross-branch → `404`, never `403` |
| Database schema, migrations, indexes | `saas-multitenant-data.md` §4–§5, `saas-cicd-workflow.md` §3 (adapted) | one forward-only idempotent Alembic revision, `down_revision = f4b2d8e6a1c9`; integer minor units with CHECK constraints; unique `(organization_id, idempotency_key)`; head pins moved in the same commit |
| Audit / data integrity | `saas-observability.md` (adapted), `common/audit.py`, Business Rules Part X | `payment.recorded` / `payment.refunded` / `payment.refused` appended; refusals committed before answering; no audit row is rewritten or deleted |
| Documentation | §11, §12, `AMSDP_Docs_Index_V1.0.md` | this report in `docs/implementation/`; register §152/§153; Docs Index Revision 202 |

**Skills.** The Skills Registry (`.clinerules` §5) lists **no installed skill packages** — verified again in this
session: no `.clinerules/skills/`, `.claude/skills/` or repository `skills/` directory exists, and no Cline skill
configuration is present in the workspace. No skill was used and **none is claimed**. The routing table's "skill
slot" for every domain above reads *none installed → governance docs*, and the governance documents were used
instead.

**Non-negotiables checked.**

| Rule | Evidence |
|---|---|
| Never log or expose secrets, tokens, keys or credentials | no credential is read by this code; `provider_status()` returns state only; the response scan test asserts no `password`/`secret`/`card_number`/`cvv`/`pin` appears in a payment response |
| The UI is never the safety boundary | the online capture route does not exist; an `online` capture is refused server-side with `503`; no request field can enable it |
| Access enforced server-side; org/branch from the token | `auth.organization_id` in every query; the request body carries no organisation or branch |
| Cross-tenant / cross-branch fails closed with **404** | `test_another_tenant_or_another_branch_is_a_non_disclosing_404` |
| `organization_id` is the only tenant key | all three tables key on `organization_id`; no second tenant column |
| Audit trail append-only | `payment.*` events only ever added; the test scans rows rather than rewriting them |
| Denials recorded, never swallowed | `ONLINE_PAYMENT_UNAVAILABLE` and `REFUND_EXCEEDS_PAYMENT` commit their `payment.refused` row before the error answer; 403/404/422 are recorded by `common/denial_audit.py` |
| Forward-only idempotent migration | `a7c4f1e93b58`; `has_table` and index-name guards; applied to `amsdp_test` only |
| Never claim an unverified capability | status below is `IMPLEMENTED · TESTED`, not `VERIFIED`; no live API or browser run was performed; no provider is claimed |

**Deviation / exception.** None in the product behaviour. One test-support change was required and is recorded
in §1.4: `purge_org` had to delete the new payment rows before the appointments and patients they reference, or
the FK would refuse the delete.

---

## 8. Gates, limits and open items

**Gates that shape this slice (unchanged).** `GATE-PAY` and `GATE-CRED` are unpassed — no provider is selected,
no contract signed, no credential exists. That is why `provider_status()` answers `available: false` and why the
online capture route is not mounted. `GATE-MSG`, `GATE-PROTECTED-FE` and the carried governance items below are
untouched by this work.

**New open items.**

| Id | Item |
|---|---|
| `VS-13-OPEN-01` | No payment provider is selected (`GATE-PAY`, `POB-15`): online capture is refused `503 ONLINE_PAYMENT_UNAVAILABLE` by design. An online refund path and live provider reconciliation wait on that selection — one adapter registered in `providers.py` is the whole change to the record shape. |
| `VS-13-OPEN-02` | No payment screen exists. The API is complete and the reason codes are machine-readable, but a UI needs `GATE-PROTECTED-FE` and the owner-authored `AppShell.js`. |
| `VS-13-OPEN-03` | `payment_reconciliation_refs` has **no writer and no route**: reconciliation reports `available: false`, `settled_minor: 0`, `references: 0`. It becomes non-empty only when a provider integration records provider references (`VS-13-OPEN-01`). |
| `VS-13-OPEN-04` | There is no refund-approval split: any holder of `appointment.modify` may append a refund up to the recorded remainder. Whether refunding needs a distinct capability or a second approver is a Product Owner decision; none was invented here. |

**Carried opens, unchanged.** `VS-12-OPEN-01`..`04`, `VS-11-OPEN-01`..`03`, `VS-09-OPEN-01`..`03`,
`VS-07-OPEN-01`/`02`, `VS-06-OPEN-01`, `VS-04-FU-02`, `VS-03-FU-01`, `M-12`/`Q-C`, `Q-3`, `Q-5`, `D-PICK-1`,
`GATE-PROTECTED-FE`, `GATE-CRED`, `GATE-MSG`, `GATE-PAY`.

**Not done.** No deployment; no migration, seed or reset on `amsdp` or `amsdp_demo`; no credential change; no
browser or live API verification; no frontend file changed; no provider selected or adapter written.

---

## 9. Where this report is written

Written under the single authoritative documentation tree required by `.clinerules` §11, in the `implementation/`
subject subfolder that already holds the `VS-01`–`VS-12` reports:
`docs/implementation/AMSDP_VS-13_Payment_Recording_Refunds_and_Provider_Boundary_Implementation_Report_V1.0.md`.
No document was migrated or renamed, so no manifest entry is required (§11). The document is registered in
`docs/governance/AMSDP_Docs_Index_V1.0.md` at **Revision 202** (§12), and the work is recorded in
`docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` at **§152** (implementation) and **§153** (publication).
