"""BMDC registration proofing: canonical format, duplicates, adapter boundary.

VS-06 (`.clinerules` §15 standing authorisation, `VS-06` of the Numbered
Vertical Slice Task List).  The doctor record already carried
``registration_number`` and a verification state; this module adds the two
missing guards and the provider boundary the slice requires:

* **Format.**  A BMDC number is captured in one canonical form (upper-case,
  ``A-Z``/``0-9``/hyphen only, 3-30 characters, starting and ending with a
  letter or digit, at least one digit, no ``--``).  Anything else is a
  deterministic 422 (:data:`BMDC_FORMAT_MESSAGE`) — the service never stores
  a guess, exactly as it refuses an unparseable mobile number.
* **Duplicates within one organization.**  One BMDC number may belong to only
  one doctor *in the tenant*; a second doctor on the same number is a 409.
  The lookup never leaves the organization.  What should happen when the same
  number appears in **two different organizations** is a named open item
  (``VS-06-OPEN-01``): this module deliberately does not invent a
  cross-organization rule and does not check across tenants.
* **Adapter boundary (VS-12).**  :class:`BmdcRegistryAdapter` is the
  provider-independent seam a future registry lookup would implement.  No
  implementation in this build performs a network call, and none can: a live
  registry needs a provider decision and `GATE-CRED`.  Verification therefore
  remains the recorded outcome of a human check (see
  ``doctor/profile.py::set_verification``).

The BMDC number is personal professional data: nothing here logs it, and the
audit payloads that carry it are the existing doctor snapshots, not log lines.
"""

import re
from typing import Optional

from fastapi import HTTPException
from sqlalchemy import func

from common.models import Doctor

#: Length bounds for a stored BMDC registration number.
BMDC_MIN_LEN = 3
BMDC_MAX_LEN = 30

#: Shape of a canonical BMDC number: letters/digits/hyphens, alphanumeric at
#: both ends.  "At least one digit" and "no double hyphen" are checked
#: separately so the failure message stays one sentence.
BMDC_PATTERN = re.compile(r"^[A-Z0-9][A-Z0-9-]*[A-Z0-9]$")

#: The one deterministic format error (VS-06 acceptance criterion 2).
BMDC_FORMAT_MESSAGE = (
    "BMDC registration number must be 3-30 characters of letters, digits and "
    "hyphens, starting and ending with a letter or digit, with at least one "
    "digit and no double hyphen (for example BMDC-A-12345)")


class BmdcFormatError(ValueError):
    """A BMDC registration number that cannot be accepted as written."""


def normalize_bmdc_number(raw) -> Optional[str]:
    """Canonical form of *raw*, or ``None`` when it is blank.

    Raises :class:`BmdcFormatError` for a malformed value.  The canonical form
    is upper-case with surrounding whitespace removed; internal whitespace is
    refused rather than silently removed, because ``A 123`` and ``A123`` are
    not demonstrably the same registration.
    """
    if raw is None:
        return None
    value = str(raw).strip().upper()
    if not value:
        return None
    if (len(value) < BMDC_MIN_LEN or len(value) > BMDC_MAX_LEN
            or not BMDC_PATTERN.match(value)
            or "--" in value
            or not any(ch.isdigit() for ch in value)):
        raise BmdcFormatError(BMDC_FORMAT_MESSAGE)
    return value


def clean_bmdc_number(raw) -> Optional[str]:
    """Validate and canonicalise a request body value, or answer 422."""
    try:
        return normalize_bmdc_number(raw)
    except BmdcFormatError as exc:
        raise HTTPException(422, str(exc))


def bmdc_in_use(session, organization_id: str, number: str,
                exclude_doctor_id: Optional[str] = None):
    """The other doctor *in this organization* already recorded on *number*.

    Scoped by organization on purpose: the cross-organization duplicate policy
    is the open item ``VS-06-OPEN-01``, so no cross-tenant match is looked for
    or disclosed.
    """
    query = session.query(Doctor).filter(
        Doctor.organization_id == organization_id,
        func.upper(Doctor.registration_number) == number)
    if exclude_doctor_id:
        query = query.filter(Doctor.id != exclude_doctor_id)
    return query.first()


def assert_bmdc_available(session, organization_id: str,
                          number: Optional[str],
                          exclude_doctor_id: Optional[str] = None) -> None:
    """Refuse a second doctor on one BMDC number within the organization."""
    if not number:
        return
    if bmdc_in_use(session, organization_id, number, exclude_doctor_id):
        raise HTTPException(
            409,
            "this BMDC registration number is already recorded for another "
            "doctor in this organization")


class BmdcLookupResult:
    """The outcome of one adapter ``lookup`` call (never a network call today)."""

    def __init__(self, outcome: str, detail: str = ""):
        self.outcome = outcome
        self.detail = detail

    def as_dict(self) -> dict:
        return {"outcome": self.outcome, "detail": self.detail}


class BmdcRegistryAdapter:
    """Provider-independent seam for a future BMDC registry lookup (VS-12).

    ``performs_lookup`` is ``False`` and :meth:`lookup` contacts nothing.  A
    real registry implementation would be a second adapter selected by
    configuration behind `GATE-CRED` and a provider decision; until then the
    verification state is set by a human through
    ``POST /api/v1/doctors/{doctor_id}/verification`` and the adapter only
    names the method recorded with that decision.
    """

    #: Recorded on every verification audit row as ``verification_method``.
    name = "manual-attestation"
    #: Whether ``lookup`` would contact an external registry.  Never in this build.
    performs_lookup = False

    def lookup(self, registration_number: str) -> BmdcLookupResult:
        # Deliberately inert: no provider is configured and none may be called
        # without GATE-CRED.  The argument is not logged.
        return BmdcLookupResult(
            outcome="not_configured",
            detail="no BMDC registry provider is configured; verification is "
                   "a recorded human check")


_ADAPTER = BmdcRegistryAdapter()


def get_bmdc_adapter() -> BmdcRegistryAdapter:
    """The single adapter used by the verification endpoint."""
    return _ADAPTER

