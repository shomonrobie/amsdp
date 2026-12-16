"""VS-13 — payment recording, refunds, reconciliation and the provider boundary.

Evidence for the slice's acceptance criteria on the real ``appointment`` service
against PostgreSQL ``amsdp_test``, with real JWTs:

1. a cash capture is recorded once; the same idempotency key with the same
   payload replays the row, and the same key with a different payload is a
   ``409 IDEMPOTENCY_CONFLICT`` that records nothing;
2. refunds and reversals are **appended** rows — the capture row is never
   updated — and a refund may not exceed what remains of the payment
   (``409 REFUND_EXCEEDS_PAYMENT``, audited);
3. no payment provider exists in this build: the status endpoint says so, the
   online capture route is not mounted, and a capture naming ``online`` is
   refused ``503 ONLINE_PAYMENT_UNAVAILABLE``, audited, and records nothing;
4. money is an integer number of minor units; a float, a string, zero or a
   negative amount is refused before it reaches the ledger;
5. no card number, expiry, CVV or mobile-financial-service PIN is accepted,
   stored or returned, and no secret appears in a response or an audit payload.

Nothing here selects or invents a payment provider.
"""

import uuid
from concurrent.futures import ThreadPoolExecutor
from datetime import date

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import inspect as sa_inspect
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError

from amsdp_test_support import (db_session, ensure_branch, ensure_doctor,
                                ensure_org, ensure_patient, ensure_user,
                                headers, load_app, purge_org)
from common.models import (Appointment, AuditEvent, Payment, PaymentRefund)
from common.payments import (ACTION_REFUSED, ACTION_REFUNDED, ACTION_RECORDED,
                             METHOD_CASH, METHOD_ONLINE)

ORG = "vs13-org"
ORG2 = "vs13-org2"
BR = "vs13-br"
BR2 = "vs13-br2"
BR_OTHER = "vs13-br-other"
DOC = "vs13-doc"
DOC2 = "vs13-doc2"
PAT = "vs13-pat"
PAT2 = "vs13-pat2"
RECP = "vs13_recp"          # receptionist at BR: appointment.modify
RECP2 = "vs13_recp2"        # receptionist at BR2: another branch, same org
RECP_O2 = "vs13_recp_o2"    # receptionist in ORG2: another tenant
ADM = "vs13_adm"            # org_admin: org.manage + appointment.*
DOCU = "vs13_doc"           # doctor: appointment.read only


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _make_appointment(*, org=ORG, branch=BR, patient=PAT, doctor=DOC) -> str:
    """One BOOKED appointment row — the payment routes only read it."""
    appt_id = f"vs13-appt-{uuid.uuid4().hex[:10]}"
    with db_session() as s:
        s.add(Appointment(id=appt_id, organization_id=org, branch_id=branch,
                          patient_id=patient, doctor_id=doctor,
                          appointment_date=date(2031, 6, 10),
                          start_time="09:00", status="BOOKED"))
        s.commit()
    return appt_id


def _key() -> str:
    return f"vs13-key-{uuid.uuid4().hex[:16]}"


def _capture(client, appt_id, *, amount=50000, method=METHOD_CASH, key=None,
             user=RECP, **extra):
    body = {"amount_minor": amount, "method": method,
            "idempotency_key": key or _key()}
    body.update(extra)
    return client.post(f"/api/v1/appointments/{appt_id}/payments",
                       headers=headers(user), json=body)


def _refund(client, payment_id, *, amount=10000, key=None, user=RECP,
            **extra):
    body = {"amount_minor": amount, "idempotency_key": key or _key()}
    body.update(extra)
    return client.post(f"/api/v1/payments/{payment_id}/refunds",
                       headers=headers(user), json=body)


def _payments(org=ORG):
    with db_session() as s:
        return [dict(id=p.id, appointment_id=p.appointment_id,
                     amount_minor=int(p.amount_minor), currency=p.currency,
                     method=p.method, receipt_number=p.receipt_number,
                     idempotency_key=p.idempotency_key, provider=p.provider,
                     branch_id=p.branch_id)
                for p in s.query(Payment).filter(
                    Payment.organization_id == org).all()]


def _refund_rows(org=ORG):
    with db_session() as s:
        return [dict(id=r.id, payment_id=r.payment_id, kind=r.kind,
                     amount_minor=int(r.amount_minor),
                     idempotency_key=r.idempotency_key, reason=r.reason)
                for r in s.query(PaymentRefund).filter(
                    PaymentRefund.organization_id == org).all()]


def _audit(action: str, org: str = ORG, *, target_id=None,
           appointment_id=None, payment_id=None):
    """Audit rows for *action*, narrowed to this test's own subject.

    The audit trail is append-only and outlives the purge, so a module-wide
    count would count earlier tests' rows.  Every assertion therefore names the
    appointment or payment it is about.
    """
    with db_session() as s:
        rows = [dict(target_id=a.target_id, actor_id=a.actor_id,
                     actor_role=a.actor_role, after=a.after or {},
                     reason=a.reason or "")
                for a in s.query(AuditEvent).filter(
                    AuditEvent.organization_id == org,
                    AuditEvent.action == action).all()]
    if target_id is not None:
        rows = [r for r in rows if r["target_id"] == target_id]
    if appointment_id is not None:
        rows = [r for r in rows
                if r["after"].get("appointment_id") == appointment_id]
    if payment_id is not None:
        rows = [r for r in rows if r["after"].get("payment_id") == payment_id]
    return rows


@pytest.fixture(scope="module")
def client():
    return TestClient(load_app("appointment"))


@pytest.fixture(autouse=True)
def _world(client):
    for org in (ORG, ORG2):
        purge_org(org)
    ensure_org(ORG)
    ensure_org(ORG2)
    ensure_branch(BR, ORG)
    ensure_branch(BR2, ORG)
    ensure_branch(BR_OTHER, ORG2)
    ensure_doctor(DOC, ORG, name="Dr. VS13", mobile="01790000001")
    ensure_doctor(DOC2, ORG2, name="Dr. VS13 B", mobile="01790000002")
    ensure_patient(PAT, ORG, name="VS13 Patient", mobile="01790000010")
    ensure_patient(PAT2, ORG2, name="VS13 Patient B", mobile="01790000020")
    ensure_user(RECP, "receptionist", ORG, BR)
    ensure_user(RECP2, "receptionist", ORG, BR2)
    ensure_user(RECP_O2, "receptionist", ORG2, BR_OTHER)
    ensure_user(ADM, "org_admin", ORG, None)
    ensure_user(DOCU, "doctor", ORG, BR)
    yield
    for org in (ORG, ORG2):
        purge_org(org)


# ---------------------------------------------------------------------------
# 3. No provider: explicit, audited, and nothing recorded
# ---------------------------------------------------------------------------

def test_provider_status_reports_no_provider_and_no_online_route(client):
    r = client.get("/api/v1/payments/provider-status", headers=headers(RECP))
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["available"] is False
    assert body["reason"] == "payment_provider_not_selected"
    assert body["registered_providers"] == []
    assert body["methods"]["cash"]["available"] is True
    assert body["methods"]["online"]["available"] is False
    # The online capture route is not mounted at all, and the API says so.
    assert body["online_capture_route_mounted"] is False
    assert body["provider"] == ""
    for forbidden in ("password", "secret", "api_key", "apikey"):
        assert forbidden not in r.text.lower()
    # A doctor holds appointment.read and may see the same honest answer.
    d = client.get("/api/v1/payments/provider-status", headers=headers(DOCU))
    assert d.status_code == 200, d.text
    assert d.json()["available"] is False


def test_online_capture_is_refused_audited_and_records_nothing(client):
    appt = _make_appointment()
    r = _capture(client, appt, amount=50000, method=METHOD_ONLINE)
    assert r.status_code == 503, r.text
    detail = r.json()["detail"]
    assert detail.startswith("ONLINE_PAYMENT_UNAVAILABLE"), detail
    assert _payments() == [], "a refused online capture must record nothing"

    audits = _audit(ACTION_REFUSED, target_id=appt)
    assert audits, "the refusal is recorded, not swallowed"
    assert audits[0]["after"]["reason"] == "online_payment_unavailable"
    assert audits[0]["after"]["method"] == METHOD_ONLINE
    assert audits[0]["target_id"] == appt
    assert audits[0]["actor_role"] == "receptionist"


def test_no_other_online_capture_route_exists(client):
    paths = client.app.openapi()["paths"]
    payment_paths = {p: sorted(ops) for p, ops in paths.items()
                     if "payment" in p}
    # Exactly the five payment paths, none of them an online charge.
    assert set(payment_paths) == {
        "/api/v1/payments/provider-status",
        "/api/v1/payments/reconciliation",
        "/api/v1/payments/{payment_id}",
        "/api/v1/payments/{payment_id}/refunds",
        "/api/v1/appointments/{appointment_id}/payments",
    }, payment_paths


# ---------------------------------------------------------------------------
# 1. A cash capture, and idempotency
# ---------------------------------------------------------------------------

def test_a_cash_capture_is_recorded_once_and_reads_back(client):
    appt = _make_appointment()
    r = _capture(client, appt, amount=50000, note="consultation")
    assert r.status_code == 201, r.text
    body = r.json()
    assert body["created"] is True
    payment = body["payment"]
    assert payment["amount_minor"] == 50000
    assert payment["currency"] == "BDT"
    assert payment["method"] == METHOD_CASH
    assert payment["appointment_id"] == appt
    assert payment["receipt_number"].startswith("RCPT-")
    assert payment["provider"] == ""

    rows = _payments()
    assert len(rows) == 1
    assert rows[0]["id"] == payment["id"]

    ledger = client.get(f"/api/v1/appointments/{appt}/payments",
                        headers=headers(RECP))
    assert ledger.status_code == 200, ledger.text
    data = ledger.json()
    assert [p["id"] for p in data["payments"]] == [payment["id"]]
    assert data["refunds"] == []
    assert data["totals"] == {"recorded_minor": 50000,
                              "refunded_minor": 0, "net_minor": 50000}

    one = client.get(f"/api/v1/payments/{payment['id']}",
                     headers=headers(RECP))
    assert one.status_code == 200, one.text
    assert one.json()["payment"]["id"] == payment["id"]

    audits = _audit(ACTION_RECORDED, appointment_id=appt)
    assert len(audits) == 1
    assert audits[0]["after"]["amount_minor"] == 50000
    assert audits[0]["after"]["receipt_number"] == payment["receipt_number"]
    assert audits[0]["actor_role"] == "receptionist"


def test_same_key_same_payload_replays_without_a_second_row(client):
    appt = _make_appointment()
    key = _key()
    first = _capture(client, appt, amount=25000, key=key)
    assert first.status_code == 201, first.text
    again = _capture(client, appt, amount=25000, key=key)
    assert again.status_code == 200, again.text
    assert again.json()["created"] is False
    assert again.json()["payment"]["id"] == first.json()["payment"]["id"]
    assert len(_payments()) == 1, "a replay must not record a second payment"
    assert len(_audit(ACTION_RECORDED, appointment_id=appt)) == 1, \
        "a replay writes no second audit"


def test_same_key_different_payload_conflicts_and_records_nothing(client):
    appt = _make_appointment()
    key = _key()
    assert _capture(client, appt, amount=25000, key=key).status_code == 201
    before = _payments()

    conflict = _capture(client, appt, amount=30000, key=key)
    assert conflict.status_code == 409, conflict.text
    assert conflict.json()["detail"].startswith("IDEMPOTENCY_CONFLICT")
    assert _payments() == before, "a conflict records no second payment"

    # The same key against a *different* appointment is a conflict too.
    other = _make_appointment()
    other_conflict = _capture(client, other, amount=25000, key=key)
    assert other_conflict.status_code == 409, other_conflict.text
    assert _payments() == before


def test_concurrent_replays_of_one_key_record_exactly_one_payment(client):
    appt = _make_appointment()
    key = _key()

    def _post(_):
        return _capture(client, appt, amount=15000, key=key).status_code

    with ThreadPoolExecutor(max_workers=4) as pool:
        codes = list(pool.map(_post, range(4)))

    assert codes.count(201) == 1, codes
    assert all(c in (200, 201) for c in codes), codes
    rows = _payments()
    assert len(rows) == 1
    assert rows[0]["amount_minor"] == 15000
    assert len(_audit(ACTION_RECORDED, appointment_id=appt)) == 1


# ---------------------------------------------------------------------------
# 2. Refunds are appended; the capture row is never updated
# ---------------------------------------------------------------------------

def test_a_refund_is_appended_and_the_capture_row_is_untouched(client):
    appt = _make_appointment()
    captured = _capture(client, appt, amount=50000).json()["payment"]
    before = _payments()

    r = _refund(client, captured["id"], amount=20000, reason="overpaid")
    assert r.status_code == 201, r.text
    body = r.json()
    assert body["created"] is True
    assert body["refund"]["amount_minor"] == 20000
    assert body["refund"]["kind"] == "refund"
    assert body["refund"]["payment_id"] == captured["id"]
    assert body["refund"]["reason"] == "overpaid"
    assert body["totals"] == {"recorded_minor": 50000,
                              "refunded_minor": 20000, "net_minor": 30000}

    # The capture row is byte-identical: same amount, same receipt, same key.
    after = _payments()
    assert after == before, "a refund must never rewrite the capture row"
    assert len(_refund_rows()) == 1

    ledger = client.get(f"/api/v1/payments/{captured['id']}",
                        headers=headers(RECP)).json()
    assert ledger["payment"]["amount_minor"] == 50000
    assert [x["amount_minor"] for x in ledger["refunds"]] == [20000]
    assert ledger["totals"]["net_minor"] == 30000

    audits = _audit(ACTION_REFUNDED, payment_id=captured["id"])
    assert len(audits) == 1
    assert audits[0]["after"]["payment_id"] == captured["id"]
    assert audits[0]["after"]["refunded_total_minor"] == 20000
    assert audits[0]["after"]["remaining_minor"] == 30000


def test_refund_may_not_exceed_the_remaining_amount(client):
    appt = _make_appointment()
    captured = _capture(client, appt, amount=50000).json()["payment"]

    over = _refund(client, captured["id"], amount=60000)
    assert over.status_code == 409, over.text
    assert over.json()["detail"].startswith("REFUND_EXCEEDS_PAYMENT")
    assert _refund_rows() == [], "a refused refund records no refund row"

    audits = _audit(ACTION_REFUSED, target_id=captured["id"])
    assert audits, "the refused refund is recorded"
    assert audits[-1]["after"]["reason"] == "refund_exceeds_payment"
    assert audits[-1]["after"]["requested_minor"] == 60000
    assert audits[-1]["after"]["remaining_minor"] == 50000

    # Two partial refunds that exactly exhaust the payment are allowed …
    assert _refund(client, captured["id"], amount=30000).status_code == 201
    assert _refund(client, captured["id"], amount=20000).status_code == 201
    # … and one more poisha beyond that is refused.
    extra = _refund(client, captured["id"], amount=1)
    assert extra.status_code == 409, extra.text
    assert extra.json()["detail"].startswith("REFUND_EXCEEDS_PAYMENT")
    assert sum(r["amount_minor"] for r in _refund_rows()) == 50000
    assert _payments()[0]["amount_minor"] == 50000


def test_a_refund_replay_is_idempotent_and_a_changed_payload_conflicts(client):
    appt = _make_appointment()
    captured = _capture(client, appt, amount=50000).json()["payment"]
    key = _key()

    first = _refund(client, captured["id"], amount=10000, key=key)
    assert first.status_code == 201, first.text
    again = _refund(client, captured["id"], amount=10000, key=key)
    assert again.status_code == 200, again.text
    assert again.json()["created"] is False
    assert again.json()["refund"]["id"] == first.json()["refund"]["id"]
    assert len(_refund_rows()) == 1

    conflict = _refund(client, captured["id"], amount=11000, key=key)
    assert conflict.status_code == 409, conflict.text
    assert conflict.json()["detail"].startswith("IDEMPOTENCY_CONFLICT")
    assert len(_refund_rows()) == 1


def test_a_reversal_is_appended_as_its_own_row_and_unknown_kinds_refused(client):
    appt = _make_appointment()
    captured = _capture(client, appt, amount=40000).json()["payment"]
    r = _refund(client, captured["id"], amount=40000, kind="reversal",
                reason="recorded in error")
    assert r.status_code == 201, r.text
    assert r.json()["refund"]["kind"] == "reversal"
    assert r.json()["totals"]["net_minor"] == 0
    assert _payments()[0]["amount_minor"] == 40000

    bad = _refund(client, captured["id"], amount=1, kind="card-chargeback")
    assert bad.status_code == 422, bad.text
    assert bad.json()["detail"].startswith("INVALID_REFUND_KIND")


def test_a_refund_for_an_unknown_payment_is_a_non_disclosing_404(client):
    r = _refund(client, "vs13-no-such-payment", amount=100)
    assert r.status_code == 404, r.text
    assert _refund_rows() == []


# ---------------------------------------------------------------------------
# 4./5. Money is an integer; no card field is accepted or stored
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("amount", [0, -1, 50000.5, 50000.0, "50000", True,
                                    None])
def test_amount_must_be_a_positive_integer_in_minor_units(client, amount):
    appt = _make_appointment()
    r = _capture(client, appt, amount=amount)
    assert r.status_code == 422, r.text
    assert _payments() == [], "an invalid amount records nothing"


def test_card_cvv_and_pin_fields_are_refused_before_the_ledger(client):
    appt = _make_appointment()
    for field, value in (("card_number", "4111111111111111"),
                         ("card_expiry", "12/30"), ("cvv", "123"),
                         ("pin", "1234"),
                         ("mobile_financial_service_pin", "1234")):
        r = _capture(client, appt, **{field: value})
        assert r.status_code == 422, (field, r.text)
        assert "Extra inputs are not permitted" in r.text, (field, r.text)
    assert _payments() == []

    captured = _capture(client, appt, amount=1000).json()["payment"]
    for field in ("card_number", "cvv", "pin"):
        bad = _refund(client, captured["id"], amount=100, **{field: "123"})
        assert bad.status_code == 422, (field, bad.text)
    assert _refund_rows() == []
    # No card value was persisted anywhere or written to the audit trail.
    with db_session() as s:
        rows = s.query(AuditEvent).filter(
            AuditEvent.organization_id == ORG).all()
        for row in rows:
            blob = repr(row.after or {}) + repr(row.before or {})
            for word in ("4111111111111111", "card_number", "cvv", "pin"):
                assert word not in blob, (word, blob)


def test_the_money_tables_have_no_card_column_and_no_update_column():
    for model in (Payment, PaymentRefund):
        cols = set(model.__table__.columns.keys())
        assert not any("card" in c or "cvv" in c or "cvc" in c for c in cols), \
            (model.__name__, sorted(cols))
        assert "pin" not in cols
        assert "pan" not in cols
        assert "expiry" not in cols
        # Append-only by shape: nothing to update, nothing to soft-delete.
        assert "updated_at" not in cols
        assert "deleted_at" not in cols


# ---------------------------------------------------------------------------
# Authorisation: existing capabilities only, and scope fails closed with 404
# ---------------------------------------------------------------------------

def test_recording_needs_appointment_modify_and_reconciliation_needs_org_manage(client):
    appt = _make_appointment()
    # No token at all.
    r = client.post(f"/api/v1/appointments/{appt}/payments",
                    json={"amount_minor": 100, "idempotency_key": _key()})
    assert r.status_code == 401, r.text
    # A doctor reads but does not modify, and holds no org.manage.
    assert _capture(client, appt, amount=100, user=DOCU).status_code == 403
    assert client.get("/api/v1/payments/reconciliation",
                      headers=headers(DOCU)).status_code == 403
    assert client.get("/api/v1/payments/reconciliation",
                      headers=headers(RECP)).status_code == 403
    assert _payments() == []
    # The doctor may still read an appointment's ledger (appointment.read).
    captured = _capture(client, appt, amount=1000).json()["payment"]
    ledger = client.get(f"/api/v1/appointments/{appt}/payments",
                        headers=headers(DOCU))
    assert ledger.status_code == 200, ledger.text
    assert ledger.json()["payments"][0]["id"] == captured["id"]
    # A branch-scoped receptionist may not refund from another branch's caller:
    # refusing closes fail shut, so the same 404 an unknown id gets.
    assert _refund(client, captured["id"], amount=100,
                   user=RECP_O2).status_code == 404


def test_another_tenant_or_another_branch_is_a_non_disclosing_404(client):
    other_org_appt = _make_appointment(org=ORG2, branch=BR_OTHER,
                                       patient=PAT2, doctor=DOC2)
    r = _capture(client, other_org_appt, amount=1000)
    assert r.status_code == 404, r.text
    assert _payments(ORG2) == []

    appt = _make_appointment()
    denied = _capture(client, appt, amount=1000, user=RECP2)
    assert denied.status_code == 404, denied.text
    assert _payments() == []

    captured = _capture(client, appt, amount=5000).json()["payment"]
    assert client.get(f"/api/v1/payments/{captured['id']}",
                      headers=headers(RECP2)).status_code == 404
    assert client.get(f"/api/v1/payments/{captured['id']}",
                      headers=headers(RECP_O2)).status_code == 404
    assert _refund(client, captured["id"], amount=1000,
                   user=RECP2).status_code == 404
    assert client.get(f"/api/v1/appointments/{appt}/payments",
                      headers=headers(RECP2)).status_code == 404
    # Nothing was written by any of the refused calls.
    assert len(_payments()) == 1
    assert _refund_rows() == []


# ---------------------------------------------------------------------------
# Reconciliation: honest while no provider exists
# ---------------------------------------------------------------------------

def test_reconciliation_reports_totals_and_no_settlement(client):
    appt = _make_appointment()
    captured = _capture(client, appt, amount=50000).json()["payment"]
    assert _refund(client, captured["id"], amount=5000).status_code == 201

    r = client.get("/api/v1/payments/reconciliation", headers=headers(ADM))
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["currency"] == "BDT"
    assert body["payments"] == 1
    assert body["recorded_minor"] == 50000
    assert body["refunded_minor"] == 5000
    assert body["net_minor"] == 45000
    recon = body["reconciliation"]
    assert recon["available"] is False
    assert recon["reason"] == "payment_provider_not_selected"
    assert recon["settled_minor"] == 0
    assert recon["references"] == 0
    assert "card" not in r.text.lower()


# ---------------------------------------------------------------------------
# No secret or card value reaches a response, and the migration is real
# ---------------------------------------------------------------------------

def test_no_secret_or_card_word_appears_in_a_payment_response(client):
    appt = _make_appointment()
    captured = _capture(client, appt, amount=12000).json()["payment"]
    responses = [
        client.get(f"/api/v1/appointments/{appt}/payments",
                   headers=headers(RECP)).text,
        client.get(f"/api/v1/payments/{captured['id']}",
                   headers=headers(RECP)).text,
        client.get("/api/v1/payments/provider-status",
                   headers=headers(RECP)).text,
    ]
    for text_body in responses:
        lowered = text_body.lower()
        for word in ("card_number", "cvv", "password", "secret", "pin"):
            assert word not in lowered, word


def test_the_migration_is_applied_and_the_database_enforces_the_checks():
    with db_session() as s:
        revision = s.execute(text("select version_num from alembic_version")).scalar()
        assert revision == "a7c4f1e93b58"
        inspector = sa_inspect(s.get_bind())
        for table in ("payments", "payment_refunds",
                      "payment_reconciliation_refs"):
            assert inspector.has_table(table), table
        payment_checks = {c["name"] for c in
                          inspector.get_check_constraints("payments")}
        assert "ck_payment_amount_positive" in payment_checks
        assert "ck_payment_currency_bdt" in payment_checks
        assert "ck_payment_method" in payment_checks
        refund_checks = {c["name"] for c in
                         inspector.get_check_constraints("payment_refunds")}
        assert "ck_refund_amount_positive" in refund_checks
        assert "ck_refund_kind" in refund_checks


def test_the_database_refuses_a_non_positive_amount_and_a_duplicate_key(client):
    appt = _make_appointment()
    key = _key()
    insert = text(
        "insert into payments (id, organization_id, appointment_id, method, "
        "amount_minor, currency, idempotency_key, receipt_number, recorded_by, "
        "recorded_role) values (:id, :org, :appt, 'cash', :amount, 'BDT', "
        ":key, :rcpt, 'vs13', 'receptionist')")
    with db_session() as s:
        with pytest.raises(IntegrityError):
            s.execute(insert, {"id": f"vs13-zero-{uuid.uuid4().hex[:8]}",
                               "org": ORG, "appt": appt, "amount": 0,
                               "key": _key(),
                               "rcpt": f"RCPT-{uuid.uuid4().hex[:8]}"})
            s.commit()
        s.rollback()
    assert _payments() == [], "the CHECK refused a zero amount"

    assert _capture(client, appt, amount=1000, key=key).status_code == 201
    with db_session() as s:
        with pytest.raises(IntegrityError):
            s.execute(insert, {"id": f"vs13-dup-{uuid.uuid4().hex[:8]}",
                               "org": ORG, "appt": appt, "amount": 1000,
                               "key": key,
                               "rcpt": f"RCPT-{uuid.uuid4().hex[:8]}"})
            s.commit()
        s.rollback()
    assert len(_payments()) == 1, "the unique key refused a second capture"

