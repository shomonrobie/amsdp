"""The facility announcement language, carried as a *server-minted* assertion.

Why this exists (R-2, decision **O-1**, Product Owner approval 2026-12-08)
------------------------------------------------------------------------
O-P3A6-14 made the facility's language authoritative for what a terminal
*speaks*: ``organization.voice_pack_policy.resolve_config`` resolves it and
``GET /api/v1/orgs/{org_id}/announcement-pack`` publishes it.  The delivery
record was left behind: ``queue_announcement_deliveries.language`` held the
terminal's own account of what it spoke (residual R-1 narrowed that account to
the declared vocabulary, but did not make it the facility's).

The two statements are not the same fact, and the difference was observable — a
terminal that played English at a Bangla facility wrote ``en``.  R-2 decides the
column must record the **resolution**, not the attestation.  The resolver cannot
be called from the queue service (separate images, separate stores; the decision
brief's findings 1–3), so the organisation service *mints* the answer it already
resolved and the queue service *verifies* it:

* :func:`mint` — called by the terminal's pack read, after
  ``resolve_config`` has decided, with the value it decided.
* :func:`verify` — called by the announcement claim, on the entry's organisation
  and before anything is recorded.

It is an assertion, not a credential
------------------------------------
Nothing here grants authority.  The token says only *"the configuration owner
resolved this language for this organisation at this moment"*.  It is signed with
the secret the platform already uses (``AMSDP_JWT_SECRET``, via
:mod:`common.auth`, so there is exactly one resolution rule for it) and names an
**audience** — ``queuing.announcement`` — that no other artefact uses: a staff
access token carries no ``iss``/``aud``/``lang``/``iat`` and is therefore
refused here, and an attestation carries no ``sub`` and is therefore refused by
``get_current_user``.  The two artefact types cannot be substituted for each
other in either direction.

What it deliberately does not do
--------------------------------
* It does not resolve anything.  The language comes *in*, decided by the service
  that owns the configuration; a queue service that resolved a language itself
  would be a second implementation of precedence.
* It does not decide who may announce.  The claim route keeps its own gate
  (``queue.manage`` / ``queue.consult``) and its own tenant and branch scoping.
* It never raises.  :func:`verify` answers ``("", reason)`` for every failure,
  because by the time a claim is made the announcement has already been spoken:
  a language record must never become a new way for playback to fail
  (``.clinerules`` §3 — the audit trail may not grow a failure boundary).
* It does not extend a claim's life.  ``exp`` is one 15-minute consultation slot
  (:data:`TTL_SECONDS`), not a session; :func:`mint` takes no TTL argument, so no
  caller can widen the window.

Vocabulary
----------
``lang`` is accepted only when :func:`common.announcement_language.announcement_language`
declares it.  The signer therefore cannot put ``"fr"`` into the announcement
record even if its own configuration were corrupted — the verifier is the second
gate, and the drop-to-``""`` rule (absence, never a substituted language) survives
R-2 intact.
"""

from __future__ import annotations

import logging
from datetime import datetime, timezone

import jwt

# ``common.auth`` owns the platform's one JWT secret-resolution rule (env var,
# with the development fallback, and a hard refusal in every other environment).
# Reusing it — rather than reading ``AMSDP_JWT_SECRET`` a second time — is what
# keeps an attestation verifiable by the service that did not mint it.
from .announcement_language import announcement_language
from .auth import _ALGO as JWT_ALGORITHM, _SECRET as JWT_SECRET

logger = logging.getLogger(__name__)

#: Who minted the assertion, and what it may be used for.  Both are required
#: claims, so neither an access token nor another service's artefact can pass.
ISSUER = "organization"
AUDIENCE = "queuing.announcement"

#: One consultation slot.  Long enough for a terminal that loaded its pack just
#: before a call; short enough that a leaked token is worth little.
TTL_SECONDS = 900

#: Refuse anything longer than this before parsing it.  A real token is ~300
#: characters; the bound exists so a claim body cannot be used to push a large
#: string through the JSON decoder.
MAX_ATTESTATION_LENGTH = 4096

#: Why a verification produced no language.  Recorded in the claim's audit event
#: beside the client's own claim, so the trail shows *which* fact was missing
#: instead of silently agreeing with the terminal.
REASON_MISSING = "missing"            # nothing was sent at all
REASON_REJECTED = "rejected"          # bad signature, wrong issuer/audience, bad shape
REASON_EXPIRED = "expired"            # signed by us, past its 15 minutes
REASON_ORG_MISMATCH = "org_mismatch"  # signed by us, for another organisation

#: Every reason :func:`verify` may report; ``""`` (the success case) is not one.
REASONS = (REASON_MISSING, REASON_REJECTED, REASON_EXPIRED, REASON_ORG_MISMATCH)

#: The claims a usable assertion must carry, in the order they are checked.
REQUIRED_CLAIMS = ("iss", "aud", "org", "lang", "iat", "exp")


def _utc(moment=None) -> datetime:
    """*moment* as an aware UTC datetime (``None`` means now)."""
    if moment is None:
        return datetime.now(timezone.utc)
    if isinstance(moment, datetime):
        return moment if moment.tzinfo else moment.replace(tzinfo=timezone.utc)
    return datetime.fromtimestamp(float(moment), timezone.utc)


def _audiences(value) -> tuple:
    """The audience claim as a tuple of strings (``aud`` may be a string or list)."""
    if isinstance(value, str):
        return (value,)
    if isinstance(value, (list, tuple)):
        return tuple(entry for entry in value if isinstance(entry, str))
    return ()


def mint(organization_id, language, *, issued_at=None) -> str:
    """Sign *language* as the facility language of *organization_id*.

    Called by the organisation service, immediately after ``resolve_config`` has
    decided — with the value it decided, so the assertion cannot disagree with the
    selection the same response carries.

    @param organization_id: the organisation whose facility this describes
    @param language: the resolved language (must be a declared one)
    @param issued_at: clock override for tests; production callers omit it
    @returns: the signed assertion, or ``""`` when it cannot be minted honestly —
              an empty organisation, or a language the vocabulary does not
              declare. A caller must then answer without an assertion rather than
              mint one that names a language it cannot vouch for.
    """
    if not isinstance(organization_id, str) or not organization_id.strip():
        return ""
    resolved = announcement_language(language)
    if not resolved:
        return ""
    issued = int(_utc(issued_at).timestamp())
    claims = {
        "iss": ISSUER,
        "aud": AUDIENCE,
        "org": organization_id.strip(),
        "lang": resolved,
        "iat": issued,
        "exp": issued + TTL_SECONDS,
    }
    return jwt.encode(claims, JWT_SECRET, algorithm=JWT_ALGORITHM)


def verify(token, organization_id, *, now=None) -> tuple:
    """The language *token* asserts for *organization_id*, and why it did not.

    Checks, in this order: **signature** (and the required claims) → ``iss`` →
    ``aud`` → ``exp`` → ``lang`` → ``org``.  The order is the contract: nothing is
    accepted before every step holds, and the recorded reason names the first step
    that failed rather than the last.

    @param token: the assertion a terminal relayed (any type; a non-string is
                  treated as absent)
    @param organization_id: the organisation of the queue entry being claimed —
                  the tenant comes from the stored entry, never from a request body
    @param now: clock override for tests; production callers omit it
    @returns: ``(language, "")`` on success, else ``("", reason)`` with *reason* one
              of :data:`REASONS`.  **Never raises.**
    """
    if not isinstance(token, str):
        return "", REASON_MISSING
    candidate = token.strip()
    if not candidate:
        return "", REASON_MISSING
    if len(candidate) > MAX_ATTESTATION_LENGTH:
        return "", REASON_REJECTED

    # Signature only: the claim-level checks below are done explicitly so the
    # documented order is the executed order (PyJWT validates ``exp`` before
    # ``aud``, which would report a doubly-invalid token as merely expired).
    try:
        claims = jwt.decode(
            candidate, JWT_SECRET, algorithms=[JWT_ALGORITHM],
            options={
                "verify_signature": True,
                "verify_aud": False,
                "verify_exp": False,
                "verify_iat": False,
                "verify_nbf": False,
                "verify_iss": False,
                "require": list(REQUIRED_CLAIMS),
            },
        )
    except jwt.PyJWTError:
        # Bad signature, wrong algorithm, malformed token, or a missing required
        # claim. All are one fact to a caller: this is not our assertion.
        return "", REASON_REJECTED

    if not isinstance(claims, dict):
        return "", REASON_REJECTED
    if claims.get("iss") != ISSUER:
        return "", REASON_REJECTED
    if AUDIENCE not in _audiences(claims.get("aud")):
        return "", REASON_REJECTED

    expires = claims.get("exp")
    issued = claims.get("iat")
    if isinstance(expires, bool) or not isinstance(expires, (int, float)):
        return "", REASON_REJECTED
    if isinstance(issued, bool) or not isinstance(issued, (int, float)):
        return "", REASON_REJECTED
    if _utc(now).timestamp() >= float(expires):
        return "", REASON_EXPIRED

    language = announcement_language(claims.get("lang"))
    if not language:
        # The signer named a language the vocabulary does not declare. Refuse
        # rather than record it; "" is absence, never a substituted language.
        return "", REASON_REJECTED
    if claims.get("org") != organization_id:
        return "", REASON_ORG_MISMATCH
    return language, ""
