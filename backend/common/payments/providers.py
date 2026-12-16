"""Payment provider boundary — provider-neutral, and **disabled** in this build (VS-13).

`GATE-PAY` and `GATE-CRED` are unpassed: no payment provider is selected, no
contract is signed and no credential exists.  VS-13 §P5 names choosing a provider
as a Product Owner act, so this module deliberately contains **no adapter at all**:
an empty registry and an explicit `disabled` answer.

Why a boundary still exists
---------------------------
So that "no provider" is a state the system reports rather than a code path that
does not exist:

* :func:`provider_status` is what the API answers — ``available: False`` with a
  reason — and it is what decides whether the online capture route is mounted
  **at all** (VS-13 §P7.1: absent and disabled server-side, not merely hidden);
* a capture request that names ``online`` is refused by the server with
  ``503 ONLINE_PAYMENT_UNAVAILABLE``, audited, and records nothing;
* when a provider *is* selected, one adapter class is registered here and the
  capture record already carries ``provider`` / ``provider_reference`` — the
  record shape does not change (VS-13 §P2).

What no provider may ever bring with it (VS-13 §P5, §P7.4)
----------------------------------------------------------
Card storage of any kind, a CVV field, a mobile-financial-service PIN.  Those
values are refused by the request models (``extra="forbid"`` on the capture
schemas) and are named in the schema review test, so "we never store a card" is
a property of the code rather than a promise in a report.
"""

from dataclasses import dataclass, field

#: The one currency the MVP records (single-country scope).  Integer minor units.
CURRENCY = "BDT"

METHOD_CASH = "cash"
METHOD_ONLINE = "online"
METHODS = (METHOD_CASH, METHOD_ONLINE)

#: Provider name that means "none selected".  It is never a real provider name.
NO_PROVIDER = ""

#: Registered adapters.  Empty by design — see the module docstring.
_ADAPTERS: dict = {}


class PaymentProviderUnavailable(RuntimeError):
    """No usable payment provider exists in this build."""


@dataclass(frozen=True)
class ChargeResult:
    """What a provider adapter would report for one charge attempt."""

    ok: bool
    provider: str
    provider_reference: str = ""
    error: str = ""
    retryable: bool = False


@dataclass
class PaymentProvider:
    """The contract a provider adapter would implement.

    It is written down now so that selecting a provider later is *one adapter
    class* and not a redesign; nothing in this build subclasses it, because
    doing so would be the provider selection `POB-15`/`GATE-PAY` reserves.
    """

    name: str = NO_PROVIDER
    channels: tuple = field(default_factory=tuple)

    def is_configured(self) -> bool:
        return False

    def unavailable_reason(self) -> str:
        return "payment_provider_not_selected"

    def create_charge(self, *, amount_minor: int, currency: str,
                      reference: str, idempotency_key: str) -> ChargeResult:
        raise NotImplementedError

    def refund(self, *, provider_reference: str, amount_minor: int,
               currency: str, idempotency_key: str) -> ChargeResult:
        raise NotImplementedError


def registered_providers() -> tuple:
    """Provider names with an adapter in this build — none."""
    return tuple(sorted(_ADAPTERS))


def provider_status() -> dict:
    """Non-secret, non-disclosing answer to "can this platform take money online?"."""
    return {
        "available": False,
        "provider": NO_PROVIDER,
        "reason": "payment_provider_not_selected",
        "registered_providers": list(registered_providers()),
        "methods": {
            METHOD_CASH: {"available": True},
            METHOD_ONLINE: {"available": False,
                            "reason": "payment_provider_not_selected"},
        },
        "currency": CURRENCY,
    }


def online_payment_available() -> bool:
    """True only when a provider adapter exists **and** is configured.

    Drives whether the online capture route is mounted at all.  With no adapter
    registered it is ``False`` in every environment, which is the honest answer.
    """
    return bool(_ADAPTERS) and provider_status()["available"]


def get_provider(name: str) -> PaymentProvider:
    """Return an adapter for *name* or raise :class:`PaymentProviderUnavailable`."""
    key = (name or "").strip().lower()
    if key not in _ADAPTERS:
        raise PaymentProviderUnavailable(
            "no payment provider is registered in this build")
    return _ADAPTERS[key]()
