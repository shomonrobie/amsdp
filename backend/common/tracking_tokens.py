"""AMSDP shared PQT tracking-token helpers (M9-B).

Used by both the appointment service (issue/lookup) and the queuing service
(transactional revocation on consultation start, and issuing from the staff
token slip) so token lifecycle stays consistent across service boundaries.

Security model (Gate 1):
- Raw token: secrets.token_urlsafe(32) → 256-bit entropy, returned once.
- token_hash = hmac_sha256(raw, pepper).hexdigest()  (UNIQUE index).
- Pepper from env AMSDP_TRACKING_PEPPER; never stored in the database.
- Revoked tokens are never reactivated; unknown/revoked are indistinguishable.

W3.2 / W3.3 (MP-12 / MP-25) additions
-------------------------------------
:func:`tracking_url` and :func:`is_plausible_raw_token` were extracted from
``appointment/tracking.py`` when the staff token slip needed to draw a QR that
resolves to the *same* patient page.  Two copies of "how a tracking URL is
built" is how a slip ends up pointing at a page that answers 404: the slip, the
QR image and the PQT page now share one builder.

:func:`existing_token_status` / :func:`issue_tracking_token_row` are the one
implementation of *issuance* (not of token generation - that stays
:func:`generate_raw_token`).  ``POST /appointments/{id}/tracking-token`` and the
slip's print route both call them, so "one active token per appointment, a
revoked one may be replaced" is decided in exactly one place.
"""
import hashlib, hmac, os, secrets
from datetime import datetime, timezone

from .models import TrackingToken

#: Where the public PQT page is served when ``AMSDP_PUBLIC_BASE_URL`` is unset.
#: Development default only; a deployment sets the environment variable.
DEFAULT_PUBLIC_BASE_URL = "http://localhost:3100"

#: ``secrets.token_urlsafe(32)`` produces 43 characters.  Anything shorter cannot
#: be a token this platform issued, so it is refused before it reaches the hash.
MIN_RAW_TOKEN_LENGTH = 32


def public_base_url() -> str:
    """The configured public base URL, without surrounding space or trailing slash.

    The **only** reader of ``AMSDP_PUBLIC_BASE_URL`` in the backend - asserted by
    ``tests/test_wave3_qr_workflow.py`` §1c, not merely intended.  Every absolute
    tracking URL is built on top of this value, so a deployment points a printed
    QR code at a new host by setting one variable, never by editing a service
    module.

    An absent, blank or whitespace-only value is the documented development
    default.  Surrounding whitespace is stripped for the same reason a trailing
    slash is: a stray space in a compose ``.env`` line would otherwise encode
    ``" http://host/track/<token>"`` into the QR, i.e. a URL no phone can open.
    """
    base = os.environ.get("AMSDP_PUBLIC_BASE_URL", "").strip().rstrip("/")
    return base or DEFAULT_PUBLIC_BASE_URL


def is_plausible_raw_token(value) -> bool:
    """Could *value* be a token this platform issued?

    A length check, not an authentication check: it lets a route answer 404 for
    obvious rubbish (a probe, a truncated QR read) without a database round-trip
    or, worse, a hash lookup that distinguishes "short" from "unknown".
    """
    return isinstance(value, str) and len(value) >= MIN_RAW_TOKEN_LENGTH


def tracking_url(raw_token: str, base: str = None) -> str:
    """The one place a PQT URL is assembled.

    The URL carries the raw token and nothing else: no patient id, no name, no
    appointment id.  That is what makes it safe to encode in a printed QR code.
    """
    return f"{(base if base is not None else public_base_url()).rstrip('/')}/track/{raw_token}"


def existing_token_status(session, appointment_id: str) -> str:
    """``'active'`` / ``'revoked'`` / ``'expired'``, or ``''`` when none exists.

    Read-only.  Callers decide what the status means for them: the issuance route
    answers 409 for ``active``, the staff slip prints without a QR and says why.

    ``active`` is answered first, from *any* row, so a historical two-row state
    (which an earlier replace path could leave behind) can never cause a second
    active token to be issued for one appointment.
    """
    active = session.query(TrackingToken).filter(
        TrackingToken.appointment_id == appointment_id,
        TrackingToken.status == "active").first()
    if active:
        return "active"
    row = session.query(TrackingToken).filter(
        TrackingToken.appointment_id == appointment_id).first()
    return row.status if row else ""


def issue_tracking_token_row(session, appointment_id: str) -> str:
    """Create the appointment's active tracking token and return the raw value.

    The raw token is returned **once**; only its hash is stored.  A revoked or
    expired row is replaced (deleted) rather than reactivated, because a revoked
    token must never become valid again.  The caller owns the commit, so the new
    token and the business operation that needed it commit together.

    An existing *active* token is not replaced here - that would silently
    invalidate a card a patient is already carrying.  Callers must ask
    :func:`existing_token_status` first; this function only issues.
    """
    raw, thash, prefix = generate_raw_token()
    previous = session.query(TrackingToken).filter(
        TrackingToken.appointment_id == appointment_id,
        TrackingToken.status != "active").all()
    for row in previous:
        session.delete(row)
    # ``tracking_tokens.appointment_id`` is UNIQUE, so the replacement has to be
    # flushed out before the new row goes in: SQLAlchemy does not know the two
    # rows collide on that column and would otherwise be free to INSERT first.
    if previous:
        session.flush()
    session.add(TrackingToken(
        id=str(secrets.token_hex(16)),
        appointment_id=appointment_id,
        token_hash=thash,
        token_prefix=prefix,
        status="active",
        eligible_at=datetime.now(timezone.utc),
    ))
    return raw


def token_prefix_of(raw_token: str) -> str:
    """The 8-character prefix a caller may log; never the token itself."""
    return (raw_token or "")[:8]


def tracking_pepper() -> bytes:
    pep = os.environ.get("AMSDP_TRACKING_PEPPER")
    if not pep:
        env = os.environ.get("AMSDP_ENV", "development")
        if env != "development":
            raise RuntimeError("AMSDP_TRACKING_PEPPER must be set outside development.")
        pep = "dev-tracking-pepper-not-for-prod"
    return pep.encode()


def token_hash(raw_token: str) -> str:
    return hmac.new(tracking_pepper(), raw_token.encode(), hashlib.sha256).hexdigest()


def generate_raw_token() -> tuple[str, str, str]:
    """Return (raw_token, token_hash, token_prefix)."""
    raw = secrets.token_urlsafe(32)
    return raw, token_hash(raw), raw[:8]


def revoke_for_appointment(session, appointment_id: str, reason: str = ""):
    """Revoke the active tracking token for an appointment.

    Runs inside the caller's session/transaction so revocation is atomic with
    the lifecycle operation that triggers it.
    """
    row = session.query(TrackingToken).filter(
        TrackingToken.appointment_id == appointment_id,
        TrackingToken.status == "active",
    ).first()
    if row:
        row.status = "revoked"
        row.revoked_at = datetime.now(timezone.utc)
    return row