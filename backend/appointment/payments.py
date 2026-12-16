"""Payments — recording, refunds, reconciliation and the disabled provider (VS-13).

What these endpoints do
-----------------------
* **Record a cash capture** against an appointment.  Idempotent by a key the
  caller supplies; a replay with the same payload returns the row that already
  exists, and the same key with a different payload is a conflict that records
  nothing.
* **Append a refund or a reversal** to a recorded payment.  The capture row is
  never updated: the refund is a new row, the refundable remainder is
  ``amount - already refunded``, and asking for more is refused and audited.
* **Read** one payment, one appointment's payments, and the organisation's
  recorded / refunded / net totals — every sum taken from the rows themselves.
* **Say that online payment is not available.**  No provider is selected
  (`GATE-PAY`, `POB-15`), so there is no online capture route at all and a
  capture that names ``online`` is refused by the server with
  ``503 ONLINE_PAYMENT_UNAVAILABLE`` and audited (VS-13 §P7.1).

What these endpoints deliberately do not do
-------------------------------------------
No new capability is introduced: recording, refunding and reading are gated on
the capabilities that already exist — ``appointment.modify`` for a write,
``appointment.read`` for a read, ``org.manage`` for the organisation-wide
reconciliation view.  The organisation comes from the token and the branch is
checked with ``branch_accessible``; a payment or appointment outside the
caller's reach answers **404**, never 403 (BR §4–§6).

No card number, expiry, CVV or mobile-financial-service PIN is accepted,
stored or returned: the request models forbid unknown fields, so a request that
carries one is refused before it reaches this module's code.
"""

from fastapi import APIRouter, Depends, HTTPException, Response
from pydantic import BaseModel, ConfigDict, Field

from common.auth import AuthContext, branch_accessible, require_permission
from common.database import SessionFactory
from common.models import Appointment, Payment, PaymentRefund
from common.payments import (METHOD_CASH, PaymentError, append_refund,
                             appointment_ledger, organisation_totals,
                             online_payment_available, payment_ledger,
                             provider_status, record_capture,
                             settlement_references)

router = APIRouter(prefix="/api/v1", tags=["payments"])

#: Refusals whose audit row is written by the ledger itself.  The route must
#: commit before it answers, or the refusal would be lost with the transaction
#: (BR §10: a denial is recorded, never silently swallowed).
RECORDED_REFUSALS = frozenset({"ONLINE_PAYMENT_UNAVAILABLE",
                               "REFUND_EXCEEDS_PAYMENT"})


class PaymentCaptureRequest(BaseModel):
    """A capture to record.  ``extra="forbid"`` is the no-card-fields guard."""

    model_config = ConfigDict(extra="forbid")

    amount_minor: int = Field(gt=0, strict=True,
                              description="amount in minor units (poisha)")
    method: str = Field(default=METHOD_CASH)
    idempotency_key: str = Field(min_length=8, max_length=120)
    note: str = Field(default="", max_length=200)


class PaymentRefundRequest(BaseModel):
    """A refund or reversal to append.  Same guard: no card field can be sent."""

    model_config = ConfigDict(extra="forbid")

    amount_minor: int = Field(gt=0, strict=True,
                              description="amount in minor units (poisha)")
    idempotency_key: str = Field(min_length=8, max_length=120)
    reason: str = Field(default="", max_length=200)
    kind: str = Field(default="refund")


def _payment_out(row: Payment) -> dict:
    """The capture as the API answers it.  No card data exists to include."""
    return {"id": row.id, "appointment_id": row.appointment_id,
            "patient_id": row.patient_id, "branch_id": row.branch_id,
            "method": row.method, "provider": row.provider or "",
            "provider_reference": row.provider_reference or "",
            "amount_minor": int(row.amount_minor), "currency": row.currency,
            "idempotency_key": row.idempotency_key,
            "receipt_number": row.receipt_number, "note": row.note or "",
            "recorded_by": row.recorded_by, "recorded_role": row.recorded_role,
            "recorded_at": row.created_at.isoformat() if row.created_at else ""}


def _refund_out(row: PaymentRefund) -> dict:
    return {"id": row.id, "payment_id": row.payment_id, "kind": row.kind,
            "amount_minor": int(row.amount_minor), "currency": row.currency,
            "reason": row.reason or "", "idempotency_key": row.idempotency_key,
            "recorded_by": row.recorded_by, "recorded_role": row.recorded_role,
            "recorded_at": row.created_at.isoformat() if row.created_at else ""}


def refusal(session, exc: PaymentError) -> HTTPException:
    """Answer a ledger refusal, keeping the refusal audit the ledger wrote."""
    if exc.code in RECORDED_REFUSALS:
        session.commit()
    else:
        session.rollback()
    return HTTPException(exc.status, f"{exc.code}: {exc.detail}")


@router.get("/payments/provider-status")
def get_provider_status(
    auth: AuthContext = Depends(require_permission("appointment.read")),
):
    """Can this deployment take money online?  No — and it says so plainly.

    No provider is named, no credential is read and nothing here is secret.
    ``online_capture_route_mounted`` is the server-side truth: the online
    capture route does not exist while no adapter is registered (VS-13 §P7.1).
    """
    status = provider_status()
    status["online_capture_route_mounted"] = online_payment_available()
    return status


@router.post("/appointments/{appointment_id}/payments", status_code=201)
def record_payment(
    appointment_id: str,
    body: PaymentCaptureRequest,
    response: Response,
    auth: AuthContext = Depends(require_permission("appointment.modify")),
):
    """Record one capture against an appointment (VS-13 §P7.1, §P7.2).

    ``201`` when a row was recorded, ``200`` when the call was an idempotent
    replay of the same payload — the caller can tell the two apart from
    ``created`` without re-reading the ledger.  An ``online`` capture is
    refused with ``503 ONLINE_PAYMENT_UNAVAILABLE`` and records nothing.
    """
    session = SessionFactory()
    try:
        appt = session.query(Appointment).filter(
            Appointment.id == appointment_id,
            Appointment.organization_id == auth.organization_id).first()
        if appt is None or not branch_accessible(auth, appt.branch_id):
            # Fail closed and non-disclosing: an appointment in another tenant
            # or another branch is indistinguishable from one that never
            # existed (BR §4–§6).
            raise HTTPException(404, "not found")
        try:
            row, created = record_capture(
                session, organization_id=auth.organization_id,
                branch_id=appt.branch_id or "", appointment_id=appt.id,
                patient_id=appt.patient_id or "", method=body.method,
                amount_minor=body.amount_minor,
                idempotency_key=body.idempotency_key,
                actor_id=auth.user_id, actor_role=auth.role, note=body.note)
        except PaymentError as exc:
            raise refusal(session, exc)
        session.commit()
        if not created:
            # The call was a replay: nothing was written this time.
            response.status_code = 200
        return {"created": created, "payment": _payment_out(row)}
    except HTTPException:
        raise
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


@router.get("/appointments/{appointment_id}/payments")
def read_appointment_payments(
    appointment_id: str,
    auth: AuthContext = Depends(require_permission("appointment.read")),
):
    """Every capture and refund for one appointment, with the sums."""
    session = SessionFactory()
    try:
        appt = session.query(Appointment).filter(
            Appointment.id == appointment_id,
            Appointment.organization_id == auth.organization_id).first()
        if appt is None or not branch_accessible(auth, appt.branch_id):
            raise HTTPException(404, "not found")
        ledger = appointment_ledger(session, organization_id=auth.organization_id,
                                    appointment_id=appt.id)
        return {"appointment_id": appt.id,
                "payments": [_payment_out(p) for p in ledger["payments"]],
                "refunds": [_refund_out(r) for r in ledger["refunds"]],
                "totals": ledger["totals"],
                "currency": ledger["payments"][0].currency
                if ledger["payments"] else "BDT"}
    except HTTPException:
        session.rollback()
        raise
    finally:
        session.close()


@router.post("/payments/{payment_id}/refunds", status_code=201)
def append_payment_refund(
    payment_id: str,
    body: PaymentRefundRequest,
    response: Response,
    auth: AuthContext = Depends(require_permission("appointment.modify")),
):
    """Append a refund or a reversal to a recorded payment (VS-13 §P7.3).

    The capture row is not touched.  A refund may not exceed what is left of
    the payment (``amount - already refunded``); asking for more answers
    ``409 REFUND_EXCEEDS_PAYMENT``, records nothing but the refusal, and is
    audited.  A replay of the same key and payload answers the row that was
    already appended, with ``200``.
    """
    session = SessionFactory()
    try:
        payment = session.query(Payment).filter(
            Payment.id == payment_id,
            Payment.organization_id == auth.organization_id).first()
        if payment is None or not branch_accessible(auth, payment.branch_id):
            raise HTTPException(404, "not found")
        try:
            row, created = append_refund(
                session, payment_id=payment.id,
                organization_id=auth.organization_id,
                amount_minor=body.amount_minor,
                idempotency_key=body.idempotency_key, reason=body.reason,
                actor_id=auth.user_id, actor_role=auth.role, kind=body.kind)
        except PaymentError as exc:
            raise refusal(session, exc)
        refunds = session.query(PaymentRefund).filter(
            PaymentRefund.payment_id == payment.id).all()
        session.commit()
        if not created:
            response.status_code = 200
        return {"created": created, "refund": _refund_out(row),
                "totals": {"recorded_minor": int(payment.amount_minor),
                           "refunded_minor": sum(int(r.amount_minor)
                                                 for r in refunds),
                           "net_minor": int(payment.amount_minor)
                           - sum(int(r.amount_minor) for r in refunds)}}
    except HTTPException:
        raise
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


@router.get("/payments/reconciliation")
def read_reconciliation(
    auth: AuthContext = Depends(require_permission("org.manage")),
):
    """Recorded / refunded / net for the organisation, and what reconciled.

    The reconciliation half is the honest part: with no provider selected
    nothing has ever been reported as settled, so ``reconciliation.available``
    is ``False`` and the reason is named.  The endpoint never invents a
    settlement (VS-13 §P7.5).  It is registered before ``/payments/{payment_id}``
    so ``reconciliation`` is not read as a payment identifier.
    """
    session = SessionFactory()
    try:
        totals = organisation_totals(session, organization_id=auth.organization_id)
        refs = settlement_references(session, organization_id=auth.organization_id)
        provider = provider_status()
        return {
            "currency": totals["currency"],
            "payments": totals["count"],
            "recorded_minor": totals["recorded_minor"],
            "refunded_minor": totals["refunded_minor"],
            "net_minor": totals["net_minor"],
            "reconciliation": {
                "available": bool(provider["available"]),
                "settled_minor": refs["settled_minor"],
                "references": refs["references"],
                "reason": provider["reason"] if not provider["available"] else "",
            },
        }
    finally:
        session.close()


@router.get("/payments/{payment_id}")
def read_payment(
    payment_id: str,
    auth: AuthContext = Depends(require_permission("appointment.read")),
):
    """One payment, its refunds and the sums the rows themselves give."""
    session = SessionFactory()
    try:
        ledger = payment_ledger(session, organization_id=auth.organization_id,
                                payment_id=payment_id)
        payment = ledger["payment"]
        if payment is None or not branch_accessible(auth, payment.branch_id):
            raise HTTPException(404, "not found")
        return {"payment": _payment_out(payment),
                "refunds": [_refund_out(r) for r in ledger["refunds"]],
                "totals": ledger["totals"], "currency": payment.currency}
    except HTTPException:
        session.rollback()
        raise
    finally:
        session.close()
