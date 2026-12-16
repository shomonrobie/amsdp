"""Provider-independent contact verification (VS-12 / Architecture §I.3–§I.5).

Modules
-------
``channels``    — the one adapter interface (`VerificationChannel`), the channels
                  that ship (`disabled`, `console`, `smtp`, `http_api` slot),
                  the configuration names and the startup coherence check.
``challenges``  — the shared challenge state machine: issue, confirm, the five
                  state words, hashing, masking, throttling and audit.

Rules honoured here
-------------------
* No provider is selected and none may be added here (`POB-15`).
* A code is never stored or logged in clear; a destination only as a mask and a
  salted hash.
* With no channel configured nothing is sent and nothing becomes verified.
"""

from .challenges import (ACTION_DELIVERY_FAILED, ACTION_ISSUED,
                         ACTION_REFUSED, ACTION_UNAVAILABLE, ACTION_VERIFIED,
                         OWNER_PATIENT, OWNER_STAFF, PURPOSE_CONTACT_CHANGE,
                         PURPOSE_REGISTRATION, STATE_EXPIRED, STATE_PENDING,
                         STATE_REJECTED, STATE_UNVERIFIED, STATE_VERIFIED,
                         STATES, ChallengeOutcome, InvalidDestination,
                         confirm_challenge, issue_challenge, latest_challenge,
                         live_challenges, mask_destination, state_for)
from .channels import (CHANNEL_CONSOLE, CHANNEL_DISABLED, CHANNEL_HTTP_API,
                       CHANNEL_SMTP, ChannelConfigError, ConsoleChannel,
                       DeliveryResult, DisabledChannel, HttpApiSmsChannel,
                       SmtpChannel, VerificationChannel,
                       assert_channel_coherent, channel_status,
                       configured_channel_name, resolve_channel, ttl_minutes)

__all__ = [
    "ACTION_DELIVERY_FAILED", "ACTION_ISSUED", "ACTION_REFUSED",
    "ACTION_UNAVAILABLE", "ACTION_VERIFIED", "CHANNEL_CONSOLE",
    "CHANNEL_DISABLED", "CHANNEL_HTTP_API", "CHANNEL_SMTP",
    "ChannelConfigError", "ChallengeOutcome", "ConsoleChannel",
    "DeliveryResult", "DisabledChannel", "HttpApiSmsChannel",
    "InvalidDestination", "OWNER_PATIENT", "OWNER_STAFF",
    "PURPOSE_CONTACT_CHANGE", "PURPOSE_REGISTRATION", "SmtpChannel", "STATES",
    "STATE_EXPIRED", "STATE_PENDING", "STATE_REJECTED", "STATE_UNVERIFIED",
    "STATE_VERIFIED", "VerificationChannel", "assert_channel_coherent",
    "channel_status", "confirm_challenge", "configured_channel_name",
    "issue_challenge", "latest_challenge", "live_challenges",
    "mask_destination", "resolve_channel", "state_for", "ttl_minutes",
]
