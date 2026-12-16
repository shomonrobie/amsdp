"""The append-only money trail (VS-13 §P7, §P9, §P10).

Two rules decide every function here:

1. **Nothing is overwritten.**  A capture is a row in ``payments``; a refund or a
   reversal is a *new* row in ``payment_refunds`` pointing at it.  The original
   payment row is never updated — not by a refund, not by a reconciliation — so
   "what did we take, and what did we give back" is read from the sum of the
   constituent rows and can be re-derived at any time.
2. **Money is an integer.**  Amounts are minor units (poisha for Taka) in an
   ``Integer`` column with a ``> 0`` check.  No float reaches this module: the
   request models declare ``int`` and pydantic refuses anything else.

Idempotency (VS-13 §P7.2) is a unique key per organisation on both the capture
and the refund table.  A replay with the same key **and the same payload** returns
the existing row (``created=False``); the same key with a *different* payload is a
conflict and records nothing — a silent "second payment" is exactly the failure
the criterion names.
"""

import uuid
from datetime import datetime, timezone

from sqlalchemy.exc import IntegrityError

from ..audit import record_audit
from ..models import Payment, PaymentReconciliationRef, PaymentRefund
from .providers import CURRENCY, METHOD_CASH, METHOD_ONLINE, online_payment_available

#: Audit actions — enumerable from the code.
ACTION_RECORDED = "payment.recorded"
ACTION_REFUNDED = "payment.refunded"
ACTION_REFUSED = "payment.refused"
ACTION_RECONCILED = "payment.reconciliation_recorded"

REFUND_KIND_REFUND = "refund"
REFUND_KIND_REVERSAL = "reversal"
REFUND_KINDS = (REFUND_KIND_REFUND, REFUND_KIND_REVERSAL)


class PaymentError(ValueError):
    """A refusal the caller can explain — never a silent success."""

    def __init__(self, code: str, status: int = 422, detail: str = ""):
        super().__init__(detail or code)
        self.code = code
        self.status = status
        self.detail = detail or code


class IdempotencyConflict(PaymentError):
    def __init__(self, detail: str = ""):
        super().__init__("IDEMPOTENCY_CONFLICT", 409, detail)


def _now() -> datetime:
    return datetime.now(timezone.utc)


def receipt_number() -> str:
    """A receipt identifier that is unique without a sequence table."""
    return "RCPT-" + uuid.uuid4().hex[:12].upper()


def validate_amount(amount_minor) -> int:
    """Minor units, a positive integer, never a float and never a string."""
    if isinstance(amount_minor, bool) or not isinstance(amount_minor, int):
        raise PaymentError("INVALID_AMOUNT", 422,
                           "amount_minor must be an integer number of minor units")
    if amount_minor <= 0:
        raise PaymentError("INVALID_AMOUNT", 422, "amount_minor must be positive")
    return amount_minor


def _insert_first_wins(session, row, model, *, organization_id: str, key: str,
                       same_payload) -> tuple:
    """Insert *row*, or return the row that won a race on the same key.

    The unique ``(organization_id, idempotency_key)`` constraint is the arbiter:
    between the idempotency read and this insert a concurrent request can write
    the same key, and the honest answer is the replay the sequential path gives
    — never a second payment and never a 500.  The insert runs inside a
    SAVEPOINT so a lost race leaves the caller's transaction usable.
    """
    try:
        with session.begin_nested():
            session.add(row)
            session.flush()
    except IntegrityError:
        session.expire_all()
        existing = session.query(model).filter(
            model.organization_id == organization_id,
            model.idempotency_key == key).first()
        if existing is None:
            raise
        if not same_payload(existing):
            raise IdempotencyConflict(
                "this idempotency key was already used for a different record")
        return existing, False
    return row, True


def record_capture(session, *, organization_id: str, branch_id: str,
                   appointment_id: str, patient_id: str, method: str,
                   amount_minor: int, idempotency_key: str,
                   actor_id: str, actor_role: str, currency: str = CURRENCY,
                   note: str = "", provider: str = "",
                   provider_reference: str = "") -> tuple[Payment, bool]:
    """Record one capture.  Returns ``(payment, created)``; the caller commits.

    ``created=False`` is an idempotent replay with an identical payload.  The
    same key with a different payload raises :class:`IdempotencyConflict`.
    """
    amount = validate_amount(amount_minor)
    if currency != CURRENCY:
        raise PaymentError("UNSUPPORTED_CURRENCY", 422,
                           f"only {CURRENCY} is recorded by this platform")
    key = (idempotency_key or "").strip()
    if not key:
        raise PaymentError("IDEMPOTENCY_KEY_REQUIRED", 422,
                           "an idempotency key is required to record a payment")
    if method not in (METHOD_CASH, METHOD_ONLINE):
        raise PaymentError("INVALID_METHOD", 422, "unknown payment method")
    if method == METHOD_ONLINE and not online_payment_available():
        # Refused server-side, and recorded: an online capture is not a thing
        # this deployment can do (VS-13 §P7.1).
        record_audit(session, service="appointment", org_id=organization_id,
                     action=ACTION_REFUSED, target_type="appointment",
                     target_id=appointment_id, actor_id=actor_id,
                     actor_role=actor_role, branch_id=branch_id or "",
                     after={"reason": "online_payment_unavailable",
                            "method": method, "amount_minor": amount},
                     reason="online payment refused: no provider is configured")
        raise PaymentError("ONLINE_PAYMENT_UNAVAILABLE", 503,
                           "no payment provider is configured")

    existing = session.query(Payment).filter(
        Payment.organization_id == organization_id,
        Payment.idempotency_key == key).first()
    if existing is not None:
        same = (existing.appointment_id == appointment_id
                and int(existing.amount_minor) == amount
                and existing.method == method
                and existing.currency == currency)
        if not same:
            raise IdempotencyConflict(
                "this idempotency key was already used for a different payment")
        return existing, False

    row = Payment(
        id=str(uuid.uuid4()), organization_id=organization_id,
        branch_id=branch_id or None, appointment_id=appointment_id,
        patient_id=patient_id or None, method=method,
        provider=(provider or None),
        provider_reference=(provider_reference or None),
        amount_minor=amount, currency=currency, idempotency_key=key,
        receipt_number=receipt_number(), note=(note or "")[:200],
        recorded_by=actor_id, recorded_role=actor_role)
    row, created = _insert_first_wins(
        session, row, Payment, organization_id=organization_id, key=key,
        same_payload=lambda e: (e.appointment_id == appointment_id
                                and int(e.amount_minor) == amount
                                and e.method == method
                                and e.currency == currency))
    if not created:
        return row, False
    record_audit(session, service="appointment", org_id=organization_id,
                 action=ACTION_RECORDED, target_type="payment", target_id=row.id,
                 actor_id=actor_id, actor_role=actor_role,
                 branch_id=branch_id or "",
                 after={"appointment_id": appointment_id, "method": method,
                        "amount_minor": amount, "currency": currency,
                        "receipt_number": row.receipt_number},
                 reason="payment recorded")
    return row, True


def append_refund(session, *, payment_id: str, organization_id: str,
                  amount_minor: int, idempotency_key: str, reason: str,
                  actor_id: str, actor_role: str,
                  kind: str = REFUND_KIND_REFUND) -> tuple[PaymentRefund, bool]:
    """Append a refund or a reversal.  The original payment row is untouched."""
    amount = validate_amount(amount_minor)
    if kind not in REFUND_KINDS:
        raise PaymentError("INVALID_REFUND_KIND", 422, "unknown refund kind")
    key = (idempotency_key or "").strip()
    if not key:
        raise PaymentError("IDEMPOTENCY_KEY_REQUIRED", 422,
                           "an idempotency key is required to record a refund")

    payment = session.query(Payment).filter(
        Payment.id == payment_id,
        Payment.organization_id == organization_id).with_for_update().first()
    if payment is None:
        raise PaymentError("PAYMENT_NOT_FOUND", 404, "not found")

    existing = session.query(PaymentRefund).filter(
        PaymentRefund.organization_id == organization_id,
        PaymentRefund.idempotency_key == key).first()
    if existing is not None:
        same = (existing.payment_id == payment.id
                and int(existing.amount_minor) == amount
                and existing.kind == kind)
        if not same:
            raise IdempotencyConflict(
                "this idempotency key was already used for a different refund")
        return existing, False

    refunded = sum(int(r.amount_minor) for r in session.query(PaymentRefund).filter(
        PaymentRefund.payment_id == payment.id).all())
    remaining = int(payment.amount_minor) - refunded
    if amount > remaining:
        record_audit(session, service="appointment", org_id=organization_id,
                     action=ACTION_REFUSED, target_type="payment",
                     target_id=payment.id, actor_id=actor_id,
                     actor_role=actor_role, branch_id=payment.branch_id or "",
                     after={"reason": "refund_exceeds_payment",
                            "requested_minor": amount,
                            "remaining_minor": remaining},
                     reason="refund exceeds the recorded payment")
        raise PaymentError("REFUND_EXCEEDS_PAYMENT", 409,
                           "a refund cannot exceed the recorded payment")

    row = PaymentRefund(
        id=str(uuid.uuid4()), organization_id=organization_id,
        payment_id=payment.id, amount_minor=amount, currency=payment.currency,
        kind=kind, reason=(reason or "")[:200], idempotency_key=key,
        recorded_by=actor_id, recorded_role=actor_role)
    row, created = _insert_first_wins(
        session, row, PaymentRefund, organization_id=organization_id, key=key,
        same_payload=lambda e: (e.payment_id == payment.id
                                and int(e.amount_minor) == amount
                                and e.kind == kind))
    if not created:
        return row, False
    record_audit(session, service="appointment", org_id=organization_id,
                 action=ACTION_REFUNDED, target_type="payment_refund",
                 target_id=row.id, actor_id=actor_id, actor_role=actor_role,
                 branch_id=payment.branch_id or "",
                 after={"payment_id": payment.id, "kind": kind,
                        "amount_minor": amount, "currency": payment.currency,
                        "refunded_total_minor": refunded + amount,
                        "remaining_minor": remaining - amount,
                        "reason": row.reason},
                 reason="payment refund appended")
    return row, True


def totals_for(payments, refunds) -> dict:
    """Recorded / refunded / net, summed from the rows themselves (VS-13 §P7.6)."""
    recorded = sum(int(p.amount_minor) for p in payments)
    refunded = sum(int(r.amount_minor) for r in refunds)
    return {"recorded_minor": recorded, "refunded_minor": refunded,
            "net_minor": recorded - refunded}


def appointment_ledger(session, *, organization_id: str,
                       appointment_id: str) -> dict:
    """Every payment for one appointment, its refunds, and the sums."""
    payments = session.query(Payment).filter(
        Payment.organization_id == organization_id,
        Payment.appointment_id == appointment_id).order_by(
        Payment.created_at, Payment.id).all()
    ids = [p.id for p in payments]
    refunds = (session.query(PaymentRefund).filter(
        PaymentRefund.organization_id == organization_id,
        PaymentRefund.payment_id.in_(ids)).order_by(
        PaymentRefund.created_at, PaymentRefund.id).all() if ids else [])
    return {"payments": payments, "refunds": refunds,
            "totals": totals_for(payments, refunds)}


def payment_ledger(session, *, organization_id: str, payment_id: str) -> dict:
    """One payment, its refunds and the sums."""
    payment = session.query(Payment).filter(
        Payment.id == payment_id,
        Payment.organization_id == organization_id).first()
    if payment is None:
        return {"payment": None, "refunds": [], "totals": {
            "recorded_minor": 0, "refunded_minor": 0, "net_minor": 0}}
    refunds = session.query(PaymentRefund).filter(
        PaymentRefund.organization_id == organization_id,
        PaymentRefund.payment_id == payment.id).order_by(
        PaymentRefund.created_at, PaymentRefund.id).all()
    return {"payment": payment, "refunds": refunds,
            "totals": totals_for([payment], refunds)}


def organisation_totals(session, *, organization_id: str,
                        branch_id: str | None = None) -> dict:
    """Recorded / refunded / net for one tenant, optionally one branch."""
    payments_q = session.query(Payment).filter(
        Payment.organization_id == organization_id)
    if branch_id:
        payments_q = payments_q.filter(Payment.branch_id == branch_id)
    payments = payments_q.all()
    ids = [p.id for p in payments]
    refunds = (session.query(PaymentRefund).filter(
        PaymentRefund.organization_id == organization_id,
        PaymentRefund.payment_id.in_(ids)).all() if ids else [])
    recorded = sum(int(p.amount_minor) for p in payments)
    refunded = sum(int(r.amount_minor) for r in refunds)
    return {"count": len(payments), "currency": CURRENCY,
            "recorded_minor": recorded, "refunded_minor": refunded,
            "net_minor": recorded - refunded}


def settlement_references(session, *, organization_id: str) -> dict:
    """What a provider has told us settled — empty while no provider exists."""
    rows = session.query(PaymentReconciliationRef).filter(
        PaymentReconciliationRef.organization_id == organization_id).all()
    return {"references": len(rows),
            "settled_minor": sum(int(r.settled_amount_minor) for r in rows),
            "available": bool(rows)}



