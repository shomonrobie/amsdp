"""The verification challenge state machine (VS-12 / Architecture §I.3, §I.4).

One table — ``account_verification_challenges`` — one state machine, two owners
(``staff`` | ``patient``), with exclusivity enforced by ``ck_challenge_one_owner``
and one live challenge per ``(owner namespace, owner, purpose)`` enforced by the
partial unique index ``uq_challenge_live_owner``.

Shared state model
------------------
``unverified`` → no completed challenge; ``pending`` → a code is out and live;
``verified`` → the code was matched and the challenge consumed; ``rejected`` →
the request was refused (rate limited, wrong code, changed contact);
``expired`` → the challenge's time ran out before it was used.  Every consumer
reports these five words and nothing of its own.

What this module guarantees
---------------------------
* The code is **generated here, hashed with a per-challenge salt and never
  stored or logged in clear**; comparison is constant time
  (``hmac.compare_digest``).
* A challenge is **single use** (``consumed_at`` is set once and never cleared)
  and **TTL bounded**.
* A destination is stored only as a mask (for display) and a salted hash; the
  full address never reaches a row, an audit payload or a log line.
* Every issue, refusal and verification writes an audit row — denials are
  recorded, never swallowed (`.clinerules` §3).
* Throttling is per contact and per principal, in the durable
  ``tracking_rate_buckets`` budget (`common.rate_limit`).
"""

import hashlib
import hmac
import logging
import secrets
import uuid
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

from ..audit import record_audit
from ..auth import _SECRET
from ..models import AccountVerificationChallenge
from ..phone import InvalidMobileNumber, normalize_bd_mobile
from ..rate_limit import hit as rate_hit
from .channels import (CHANNEL_DISABLED, ChannelConfigError, VerificationChannel,
                       resolve_channel, ttl_minutes)

logger = logging.getLogger("amsdp.verification")

#: The shared state vocabulary every consumer reports.
STATE_UNVERIFIED = "unverified"
STATE_PENDING = "pending"
STATE_VERIFIED = "verified"
STATE_REJECTED = "rejected"
STATE_EXPIRED = "expired"

STATES = (STATE_UNVERIFIED, STATE_PENDING, STATE_VERIFIED, STATE_REJECTED,
          STATE_EXPIRED)

OWNER_STAFF = "staff"
OWNER_PATIENT = "patient"

PURPOSE_REGISTRATION = "registration"
PURPOSE_CONTACT_CHANGE = "contact_change"
PURPOSES = (PURPOSE_REGISTRATION, PURPOSE_CONTACT_CHANGE)

#: Audit actions.  Named once so a reader can enumerate them from the code.
ACTION_ISSUED = "verification.challenge.issued"
ACTION_UNAVAILABLE = "verification.channel.unavailable"
ACTION_DELIVERY_FAILED = "verification.delivery.failed"
ACTION_REFUSED = "verification.confirm.refused"
ACTION_VERIFIED = "verification.confirm.verified"

#: Refusals, with the status each is answered with.  The detail string is
#: uniform: it never says whether an account exists.
REFUSAL_INVALID_CODE = ("invalid_code", 400)
REFUSAL_ALREADY_CONSUMED = ("challenge_already_consumed", 409)
REFUSAL_EXPIRED = ("challenge_expired", 410)
REFUSAL_ATTEMPTS_EXCEEDED = ("challenge_attempts_exceeded", 429)
REFUSAL_CONTACT_CHANGED = ("contact_changed", 409)
REFUSAL_RATE_LIMITED = ("rate_limited", 429)
REFUSAL_CHANNEL_UNAVAILABLE = ("channel_not_configured", 503)
REFUSAL_CHANNEL_NOT_APPLICABLE = ("channel_not_applicable", 503)

CODE_LENGTH = 6
MAX_ATTEMPTS = 5

#: Abuse budgets (P9: throttling per principal and per contact).
START_CONTACT_LIMIT = 3
START_CONTACT_WINDOW = 600
START_PRINCIPAL_LIMIT = 10
START_PRINCIPAL_WINDOW = 3600
CONFIRM_CONTACT_LIMIT = 20
CONFIRM_CONTACT_WINDOW = 900


class InvalidDestination(ValueError):
    """The contact cannot be normalised for the channel it was given to."""


@dataclass
class ChallengeOutcome:
    """What the caller reports.  ``status_code`` is the HTTP status to answer."""

    state: str
    reason: str = ""
    status_code: int = 200
    challenge_id: str = ""
    channel: str = ""
    destination_masked: str = ""
    expires_at: datetime | None = None
    delivered: bool = False


def _now() -> datetime:
    return datetime.now(timezone.utc)


def _as_utc(value):
    if value is None:
        return None
    return value if value.tzinfo else value.replace(tzinfo=timezone.utc)


# ---------------------------------------------------------------------------
# Destinations: normalise, mask, hash
# ---------------------------------------------------------------------------

def _pepper() -> str:
    """Server-side pepper for destination hashes.

    A dedicated variable when the operator sets one; the application secret
    otherwise.  Neither value is ever logged.
    """
    import os
    return os.environ.get("AMSDP_VERIFICATION_PEPPER") or _SECRET


def destination_kind_of(channel_name: str, destination: str) -> str:
    """``email`` when the destination looks like one, ``mobile`` otherwise."""
    if channel_name in ("smtp", "email"):
        return "email"
    text = str(destination or "")
    if "@" in text:
        return "email"
    return "mobile"


def normalise_destination(channel_name: str, destination: str) -> str:
    """Canonical form used for the salted hash.

    The same contact typed as ``+8801711111111`` and ``01711111111`` must hash
    to the same value, or a code delivered to one form would not verify the
    other.  Raises :class:`InvalidDestination` for a value that is not a contact.
    """
    raw = str(destination or "").strip()
    if not raw:
        raise InvalidDestination("destination is required")
    if destination_kind_of(channel_name, raw) == "email":
        if "@" not in raw or raw.startswith("@") or raw.endswith("@"):
            raise InvalidDestination("invalid e-mail address")
        return raw.lower()
    try:
        return normalize_bd_mobile(raw)
    except InvalidMobileNumber as exc:
        raise InvalidDestination(str(exc))


def mask_destination(channel_name: str, destination: str) -> str:
    """The only form of a destination that may reach a row, audit payload or log."""
    try:
        normalised = normalise_destination(channel_name, destination)
    except InvalidDestination:
        return "****"
    if destination_kind_of(channel_name, normalised) == "email":
        local, _, domain = normalised.partition("@")
        head = local[:1] or "*"
        domain_head = domain[:1] or "*"
        tail = domain.rsplit(".", 1)[1] if "." in domain else ""
        return f"{head}***@{domain_head}***" + (f".{tail}" if tail else "")
    if len(normalised) < 5:
        return "****"
    return normalised[:3] + "****" + normalised[-4:]


def destination_hash(channel_name: str, destination: str) -> str:
    """SHA-256 over the normalised destination with the server pepper."""
    normalised = normalise_destination(channel_name, destination)
    material = f"{channel_name}:{normalised}:{_pepper()}".encode("utf-8")
    return hashlib.sha256(material).hexdigest()


# ---------------------------------------------------------------------------
# Codes: generate, digest, compare
# ---------------------------------------------------------------------------

def generate_code() -> str:
    """A six-digit numeric code from the OS entropy source."""
    return f"{secrets.randbelow(10 ** CODE_LENGTH):0{CODE_LENGTH}d}"


def _code_salt() -> str:
    return secrets.token_hex(16)


def _code_digest(code: str, salt: str) -> str:
    return hashlib.sha256(f"{salt}:{code}".encode("utf-8")).hexdigest()


def code_matches(code: str, code_hash: str, code_salt: str) -> bool:
    """Constant-time comparison of a presented code against its stored digest."""
    if not code or not code_hash or not code_salt:
        return False
    return hmac.compare_digest(_code_digest(str(code), code_salt), code_hash)


# ---------------------------------------------------------------------------
# Audit helpers — one shape for every verification event
# ---------------------------------------------------------------------------

def _audit(session, *, organization_id: str, action: str, owner_kind: str,
           target_type: str, target_id: str, actor_id: str, actor_role: str,
           service: str, after: dict, reason: str = "") -> None:
    """Write one audit row.  ``after`` carries a mask, never a destination or code."""
    record_audit(session, service=service, org_id=organization_id,
                 action=action, target_type=target_type, target_id=target_id,
                 actor_id=actor_id or target_id, actor_role=actor_role or owner_kind,
                 after=after, reason=reason)


def _owner_target(owner_kind: str, owner_id: str, challenge_id: str = "") -> tuple[str, str]:
    if challenge_id:
        return "verification_challenge", challenge_id
    return owner_kind, owner_id


# ---------------------------------------------------------------------------
# Issue
# ---------------------------------------------------------------------------

def live_challenges(session, *, owner_kind: str, owner_id: str, purpose: str):
    """Challenges of this owner and purpose that are neither consumed nor superseded."""
    query = session.query(AccountVerificationChallenge).filter(
        AccountVerificationChallenge.owner_kind == owner_kind,
        AccountVerificationChallenge.purpose == purpose,
        AccountVerificationChallenge.consumed_at.is_(None),
        AccountVerificationChallenge.superseded_at.is_(None))
    if owner_kind == OWNER_STAFF:
        query = query.filter(AccountVerificationChallenge.staff_user_id == owner_id)
    else:
        query = query.filter(AccountVerificationChallenge.patient_account_id == owner_id)
    return query.all()


def issue_challenge(session, *, owner_kind: str, owner_id: str,
                    organization_id: str, purpose: str, destination: str,
                    locale: str = "en", service: str = "patient",
                    actor_id: str = "", actor_role: str = "",
                    channel: VerificationChannel | None = None,
                    now: datetime | None = None,
                    ttl: int | None = None,
                    max_attempts: int = MAX_ATTEMPTS,
                    transport=None) -> ChallengeOutcome:
    """Issue one challenge and report the delivery honestly.

    The caller owns the commit.  Nothing is marked verified here; an absent or
    failing channel leaves the owner exactly as it was and says so.
    """
    if owner_kind not in (OWNER_STAFF, OWNER_PATIENT):
        raise ValueError("unknown owner kind")
    if purpose not in PURPOSES:
        raise ValueError("unknown verification purpose")
    moment = _as_utc(now) or _now()

    # 1. The channel is chosen by configuration, never by the request.
    if channel is None:
        try:
            channel = resolve_channel(transport=transport)
        except ChannelConfigError as exc:
            _audit(session, organization_id=organization_id, action=ACTION_UNAVAILABLE,
                   owner_kind=owner_kind, target_type=owner_kind, target_id=owner_id,
                   actor_id=actor_id, actor_role=actor_role, service=service,
                   after={"channel": "misconfigured", "reason": str(exc)[:200]},
                   reason="verification channel misconfigured")
            return ChallengeOutcome(state=STATE_UNVERIFIED,
                                    reason=REFUSAL_CHANNEL_UNAVAILABLE[0],
                                    status_code=REFUSAL_CHANNEL_UNAVAILABLE[1])

    if not channel.is_configured():
        reason = channel.unavailable_reason() or REFUSAL_CHANNEL_UNAVAILABLE[0]
        _audit(session, organization_id=organization_id, action=ACTION_UNAVAILABLE,
               owner_kind=owner_kind, target_type=owner_kind, target_id=owner_id,
               actor_id=actor_id, actor_role=actor_role, service=service,
               after={"channel": channel.name, "reason": reason,
                      "state": STATE_UNVERIFIED},
               reason="no verification channel is configured")
        return ChallengeOutcome(state=STATE_UNVERIFIED,
                                reason=REFUSAL_CHANNEL_UNAVAILABLE[0],
                                status_code=REFUSAL_CHANNEL_UNAVAILABLE[1],
                                channel=channel.name)

    try:
        normalised = normalise_destination(channel.name, destination)
        kind = destination_kind_of(channel.name, normalised)
        masked = mask_destination(channel.name, normalised)
        digest = destination_hash(channel.name, normalised)
    except InvalidDestination:
        _audit(session, organization_id=organization_id, action=ACTION_UNAVAILABLE,
               owner_kind=owner_kind, target_type=owner_kind, target_id=owner_id,
               actor_id=actor_id, actor_role=actor_role, service=service,
               after={"channel": channel.name, "reason": "invalid_destination",
                      "state": STATE_UNVERIFIED},
               reason="verification destination is unusable")
        return ChallengeOutcome(state=STATE_REJECTED, reason="invalid_destination",
                                status_code=422, channel=channel.name)

    # A channel that cannot carry this contact kind must not pretend it can.
    if channel.destination_kind not in ("any", kind):
        _audit(session, organization_id=organization_id, action=ACTION_UNAVAILABLE,
               owner_kind=owner_kind, target_type=owner_kind, target_id=owner_id,
               actor_id=actor_id, actor_role=actor_role, service=service,
               after={"channel": channel.name,
                      "reason": REFUSAL_CHANNEL_NOT_APPLICABLE[0],
                      "destination_masked": masked, "state": STATE_UNVERIFIED},
               reason="configured channel cannot carry this contact kind")
        return ChallengeOutcome(state=STATE_UNVERIFIED,
                                reason=REFUSAL_CHANNEL_NOT_APPLICABLE[0],
                                status_code=REFUSAL_CHANNEL_NOT_APPLICABLE[1],
                                channel=channel.name, destination_masked=masked)

    # 2. Abuse budgets: per contact and per principal.
    allowed, _, _ = rate_hit(
        session, f"verification:start:contact:{digest}",
        limit=START_CONTACT_LIMIT, window_seconds=START_CONTACT_WINDOW, now=moment)
    if allowed:
        allowed, _, _ = rate_hit(
            session, f"verification:start:principal:{owner_kind}:{owner_id}",
            limit=START_PRINCIPAL_LIMIT, window_seconds=START_PRINCIPAL_WINDOW,
            now=moment)
    if not allowed:
        _audit(session, organization_id=organization_id, action=ACTION_REFUSED,
               owner_kind=owner_kind, target_type=owner_kind, target_id=owner_id,
               actor_id=actor_id, actor_role=actor_role, service=service,
               after={"channel": channel.name, "reason": REFUSAL_RATE_LIMITED[0],
                      "destination_masked": masked, "state": STATE_REJECTED,
                      "stage": "issue"},
               reason="verification request throttled")
        return ChallengeOutcome(state=STATE_REJECTED,
                                reason=REFUSAL_RATE_LIMITED[0],
                                status_code=REFUSAL_RATE_LIMITED[1],
                                channel=channel.name, destination_masked=masked)

    # 3. A resend supersedes the live challenge of this owner and purpose only.
    for previous in live_challenges(session, owner_kind=owner_kind,
                                    owner_id=owner_id, purpose=purpose):
        previous.superseded_at = moment

    # 4. Deliver first: a failed send is not a verification and leaves no row.
    code = generate_code()
    send_result = channel.send(destination=normalised, code=code, locale=locale,
                               purpose=purpose)
    if not send_result.ok:
        _audit(session, organization_id=organization_id, action=ACTION_DELIVERY_FAILED,
               owner_kind=owner_kind, target_type=owner_kind, target_id=owner_id,
               actor_id=actor_id, actor_role=actor_role, service=service,
               after={"channel": channel.name,
                      "error": (send_result.error or "delivery_failed")[:80],
                      "destination_masked": masked, "state": STATE_UNVERIFIED},
               reason="verification message was not accepted by the channel")
        return ChallengeOutcome(state=STATE_UNVERIFIED, reason="delivery_failed",
                                status_code=503, channel=channel.name,
                                destination_masked=masked, delivered=False)

    # 5. Record the hashed challenge.
    salt = _code_salt()
    minutes = ttl if ttl is not None else ttl_minutes()
    expires_at = moment + timedelta(minutes=minutes)
    row = AccountVerificationChallenge(
        id=str(uuid.uuid4()),
        owner_kind=owner_kind,
        staff_user_id=owner_id if owner_kind == OWNER_STAFF else None,
        patient_account_id=owner_id if owner_kind == OWNER_PATIENT else None,
        organization_id=organization_id,
        purpose=purpose,
        channel=channel.name,
        destination_masked=masked,
        destination_hash=digest,
        code_hash=_code_digest(code, salt),
        code_salt=salt,
        attempts=0,
        max_attempts=int(max_attempts or MAX_ATTEMPTS),
        sent_at=moment,
        expires_at=expires_at,
    )
    session.add(row)
    session.flush()

    _audit(session, organization_id=organization_id, action=ACTION_ISSUED,
           owner_kind=owner_kind, target_type="verification_challenge",
           target_id=row.id, actor_id=actor_id, actor_role=actor_role,
           service=service,
           after={"channel": channel.name, "destination_masked": masked,
                  "purpose": purpose, "state": STATE_PENDING,
                  "expires_at": expires_at.isoformat(),
                  "provider_reference": send_result.provider_reference or ""},
           reason="verification challenge issued")
    return ChallengeOutcome(state=STATE_PENDING, challenge_id=row.id,
                            channel=channel.name, destination_masked=masked,
                            expires_at=expires_at, delivered=True, status_code=202)


# ---------------------------------------------------------------------------
# Confirm
# ---------------------------------------------------------------------------

def _owned_query(session, *, owner_kind: str, owner_id: str, purpose: str):
    query = session.query(AccountVerificationChallenge).filter(
        AccountVerificationChallenge.owner_kind == owner_kind,
        AccountVerificationChallenge.purpose == purpose)
    if owner_kind == OWNER_STAFF:
        query = query.filter(AccountVerificationChallenge.staff_user_id == owner_id)
    else:
        query = query.filter(AccountVerificationChallenge.patient_account_id == owner_id)
    return query


def latest_challenge(session, *, owner_kind: str, owner_id: str, purpose: str,
                     lock: bool = True):
    """The most recent challenge of this owner and purpose (row-locked by default)."""
    query = _owned_query(session, owner_kind=owner_kind, owner_id=owner_id,
                         purpose=purpose).order_by(
        AccountVerificationChallenge.sent_at.desc(),
        AccountVerificationChallenge.id.desc())
    if lock:
        query = query.with_for_update()
    return query.first()


def state_for(session, *, owner_kind: str, owner_id: str, purpose: str,
              now: datetime | None = None) -> str:
    """The shared verification state of one owner and purpose.

    One of ``unverified`` | ``pending`` | ``verified`` | ``expired``.  ``rejected``
    is a property of a request, not of an owner, so it is never returned here.
    """
    moment = _as_utc(now) or _now()
    latest = latest_challenge(session, owner_kind=owner_kind, owner_id=owner_id,
                              purpose=purpose, lock=False)
    if latest is None:
        return STATE_UNVERIFIED
    if latest.consumed_at is not None:
        return STATE_VERIFIED
    if latest.superseded_at is not None or _as_utc(latest.expires_at) <= moment:
        return STATE_EXPIRED
    return STATE_PENDING


def confirm_challenge(session, *, owner_kind: str, owner_id: str,
                      organization_id: str, purpose: str, code: str,
                      current_destination: str, service: str = "patient",
                      actor_id: str = "", actor_role: str = "",
                      now: datetime | None = None) -> ChallengeOutcome:
    """Exchange a code for a verified state — once, and only while it is valid.

    The refusal order is the Architecture §I.3 order: consumed, then
    superseded/expired, then attempts exhausted, then a wrong code, then a
    destination that is no longer the one the code was sent to.  Every refusal is
    audited; none of them discloses whether an account exists.
    """
    if owner_kind not in (OWNER_STAFF, OWNER_PATIENT):
        raise ValueError("unknown owner kind")
    moment = _as_utc(now) or _now()

    def refuse(reason, state, row, extra=None):
        payload = {"reason": reason[0], "state": state, "purpose": purpose,
                   "channel": row.channel if row is not None else "",
                   "destination_masked": row.destination_masked if row is not None else "",
                   "attempts": int(row.attempts or 0) if row is not None else 0}
        payload.update(extra or {})
        _audit(session, organization_id=organization_id, action=ACTION_REFUSED,
               owner_kind=owner_kind,
               target_type="verification_challenge" if row is not None else owner_kind,
               target_id=row.id if row is not None else owner_id,
               actor_id=actor_id, actor_role=actor_role, service=service,
               after=payload, reason="verification confirmation refused")
        return ChallengeOutcome(
            state=state, reason=reason[0], status_code=reason[1],
            challenge_id=row.id if row is not None else "",
            channel=row.channel if row is not None else "",
            destination_masked=row.destination_masked if row is not None else "")

    row = latest_challenge(session, owner_kind=owner_kind, owner_id=owner_id,
                           purpose=purpose)
    if row is None:
        return refuse(REFUSAL_INVALID_CODE, STATE_REJECTED, None)

    # Confirm attempts are throttled per contact as well as per challenge.
    try:
        digest = destination_hash(row.channel, current_destination)
    except InvalidDestination:
        digest = ""
    if digest:
        allowed, _, _ = rate_hit(
            session, f"verification:confirm:contact:{digest}",
            limit=CONFIRM_CONTACT_LIMIT, window_seconds=CONFIRM_CONTACT_WINDOW,
            now=moment)
        if not allowed:
            return refuse(REFUSAL_RATE_LIMITED, STATE_REJECTED, row)

    if row.consumed_at is not None:
        return refuse(REFUSAL_ALREADY_CONSUMED, STATE_REJECTED, row)

    if row.superseded_at is not None or _as_utc(row.expires_at) <= moment:
        return refuse(REFUSAL_EXPIRED, STATE_EXPIRED, row)

    if int(row.attempts or 0) >= int(row.max_attempts or MAX_ATTEMPTS):
        return refuse(REFUSAL_ATTEMPTS_EXCEEDED, STATE_REJECTED, row)

    if not code_matches(str(code or ""), row.code_hash, row.code_salt):
        row.attempts = int(row.attempts or 0) + 1
        session.flush()
        return refuse(REFUSAL_INVALID_CODE, STATE_REJECTED, row)

    # A code proves possession of *that* destination and of nothing else.
    if not digest or digest != row.destination_hash:
        row.superseded_at = moment
        session.flush()
        return refuse(REFUSAL_CONTACT_CHANGED, STATE_REJECTED, row)

    row.consumed_at = moment
    session.flush()
    _audit(session, organization_id=organization_id, action=ACTION_VERIFIED,
           owner_kind=owner_kind, target_type="verification_challenge",
           target_id=row.id, actor_id=actor_id, actor_role=actor_role,
           service=service,
           after={"channel": row.channel,
                  "destination_masked": row.destination_masked,
                  "purpose": purpose, "state": STATE_VERIFIED},
           reason="verification code exchanged for a verified state")
    return ChallengeOutcome(state=STATE_VERIFIED, status_code=200,
                            challenge_id=row.id, channel=row.channel,
                            destination_masked=row.destination_masked,
                            delivered=True)
