"""Payments — the append-only money trail and a disabled provider boundary (VS-13).

Modules
-------
``providers`` — the provider-neutral charge/refund contract and the **disabled**
                state: no adapter is registered, because choosing a provider is
                a Product Owner act (`GATE-PAY`, `GATE-CRED`).
``ledger``    — the money trail: capture, append-only refund/reversal, the
                totals a report must agree with, and settlement references.

Rules honoured here
-------------------
* Amounts and currency are integers (minor units), never floats.
* Nothing is overwritten: a refund appends a row, the capture row stays as it was.
* No card number, CVV or mobile-financial-service PIN exists in any schema or
  request model; they are refused by the request schemas (``extra="forbid"``).
* Provider secrets would come from configuration only; none exists in this build.
"""

from .ledger import (ACTION_RECONCILED, ACTION_RECORDED, ACTION_REFUSED,
                     ACTION_REFUNDED, REFUND_KIND_REFUND, REFUND_KIND_REVERSAL,
                     REFUND_KINDS, IdempotencyConflict, PaymentError,
                     append_refund, appointment_ledger, organisation_totals,
                     payment_ledger, receipt_number, record_capture,
                     settlement_references, totals_for)
from .providers import (CURRENCY, METHOD_CASH, METHOD_ONLINE, METHODS,
                        NO_PROVIDER, ChargeResult, PaymentProvider,
                        PaymentProviderUnavailable, get_provider,
                        online_payment_available, provider_status,
                        registered_providers)

__all__ = [
    "ACTION_RECONCILED", "ACTION_RECORDED", "ACTION_REFUSED", "ACTION_REFUNDED",
    "CURRENCY", "ChargeResult", "IdempotencyConflict", "METHODS", "METHOD_CASH",
    "METHOD_ONLINE", "NO_PROVIDER", "PaymentError", "PaymentProvider",
    "PaymentProviderUnavailable", "REFUND_KINDS", "REFUND_KIND_REFUND",
    "REFUND_KIND_REVERSAL", "append_refund", "appointment_ledger",
    "get_provider", "online_payment_available", "organisation_totals",
    "payment_ledger", "provider_status", "receipt_number", "record_capture",
    "registered_providers", "settlement_references", "totals_for",
]
