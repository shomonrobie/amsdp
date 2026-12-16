"""Provider-independent verification channels (VS-12 / Architecture §I.3, §I.5).

Why this module exists
----------------------
`POB-15` requires a **provider-independent adapter** with mobile OTP as the
preferred Bangladesh-facing channel and e-mail verification as the MVP
alternative — while **no provider is selected** (`Q-A`, `B-2`).  Every consumer
therefore talks to one interface and never to a vendor::

    VerificationChannel.send(destination=…, code=…) -> DeliveryResult

What ships in this build
------------------------
``disabled``  — the default.  Not configured, sends nothing, fails explicitly.
``console``   — **development only**; records a delivery in an in-process sink so
                a developer can complete a verification locally.  It writes the
                code to memory, never to a log (VS-12 P7.5), and selecting it
                outside ``development`` is a configuration error.
``smtp``      — the first concrete e-mail channel.  Configured only when
                ``AMSDP_SMTP_HOST`` and ``AMSDP_SMTP_FROM`` are present; with
                them absent it is *not configured* and says so.
``http_api``  — the SMS gateway slot.  **No adapter is registered**: the SMS
                provider is open (`POB-15`), and inventing a gateway contract
                here would be exactly the vendor choice the ruling forbids.
                Selecting it is a configuration error, not a silent failure.

Startup coherence (Architecture §I.3)
-------------------------------------
``production`` with ``console``, ``smtp`` without a host, ``http_api`` without
an adapter → **refuse to start** rather than fail per request:
:func:`assert_channel_coherent` raises :class:`ChannelConfigError`.

Secrets and personal data
-------------------------
No credential, destination or code is ever logged by this module.  Values come
from the environment only (`.clinerules` §3, §13.3); the names are the ones
Architecture §I.5 fixes and no others.
"""

import logging
import os
import smtplib
import uuid
from dataclasses import dataclass
from email.message import EmailMessage

logger = logging.getLogger("amsdp.verification")

CHANNEL_DISABLED = "disabled"
CHANNEL_CONSOLE = "console"
CHANNEL_SMTP = "smtp"
CHANNEL_HTTP_API = "http_api"

KNOWN_CHANNELS = (CHANNEL_DISABLED, CHANNEL_CONSOLE, CHANNEL_SMTP,
                  CHANNEL_HTTP_API)

DEFAULT_CHANNEL = CHANNEL_DISABLED
DEFAULT_TTL_MINUTES = 1440
DEFAULT_TIMEOUT_SECONDS = 10

#: `POB-15` facts restated for the status payload — preference, availability and
#: selection are three separate things and the API reports them as three.
PREFERRED_CHANNEL = "sms"
MVP_ALTERNATIVE = "email"


class ChannelConfigError(RuntimeError):
    """The configured verification channel is incoherent; the service must not start."""


@dataclass(frozen=True)
class DeliveryResult:
    """Outcome of one delivery attempt.  ``ok`` means the channel accepted it."""

    ok: bool
    channel: str
    provider_reference: str = ""
    error: str = ""
    retryable: bool = False


class VerificationChannel:
    """The one interface every consumer uses.  Never a vendor SDK."""

    name = CHANNEL_DISABLED
    #: Which contact kind this channel can carry: ``mobile`` | ``email`` | ``any``.
    destination_kind = "any"

    def is_configured(self) -> bool:
        return False

    def unavailable_reason(self) -> str:
        return "channel_not_configured"

    def send(self, *, destination: str, code: str, locale: str = "en",
             purpose: str = "registration") -> DeliveryResult:
        raise NotImplementedError


class DisabledChannel(VerificationChannel):
    """The default: nothing is configured and the caller is told so plainly."""

    name = CHANNEL_DISABLED
    destination_kind = "any"

    def is_configured(self) -> bool:
        return False

    def unavailable_reason(self) -> str:
        return "channel_not_configured"

    def send(self, *, destination: str, code: str, locale: str = "en",
             purpose: str = "registration") -> DeliveryResult:
        return DeliveryResult(ok=False, channel=self.name,
                              error="channel_not_configured")


class ConsoleChannel(VerificationChannel):
    """Development-only sink.

    It exists so a developer can finish a verification on a machine that has no
    relay.  The delivered message is appended to ``sink`` — an in-process list —
    and **never logged**: VS-12 P7.5 forbids a verification code in any log line,
    and a channel that prints codes into the log is the failure mode that rule
    names.  ``smtp`` is the MVP alternative; this is not a delivery channel.
    """

    name = CHANNEL_CONSOLE
    destination_kind = "any"

    def __init__(self, sink=None):
        self.sink = sink if sink is not None else []

    def is_configured(self) -> bool:
        return True

    def send(self, *, destination: str, code: str, locale: str = "en",
             purpose: str = "registration") -> DeliveryResult:
        if not destination or not code:
            return DeliveryResult(ok=False, channel=self.name,
                                  error="missing destination or code")
        reference = f"console-{uuid.uuid4().hex[:12]}"
        self.sink.append({"channel": self.name, "destination": destination,
                          "code": code, "locale": locale, "purpose": purpose,
                          "provider_reference": reference})
        logger.info("verification delivery accepted by the development console "
                    "sink (reference %s)", reference)
        return DeliveryResult(ok=True, channel=self.name,
                              provider_reference=reference)


class SmtpChannel(VerificationChannel):
    """E-mail verification over SMTP — configured only when a relay is set.

    The relay is configuration, not a product decision: with ``AMSDP_SMTP_HOST``
    and ``AMSDP_SMTP_FROM`` absent the channel reports **not configured** and no
    message is sent.  ``transport`` exists so the contract suite can exercise a
    configured send without a network call; production never passes one.
    """

    name = CHANNEL_SMTP
    destination_kind = "email"

    def __init__(self, host: str = "", port: int = 587, username: str = "",
                 password: str = "", sender: str = "", starttls: bool = True,
                 timeout: int = DEFAULT_TIMEOUT_SECONDS, transport=None):
        self.host = (host or "").strip()
        self.port = int(port or 587)
        self.username = username or ""
        self.password = password or ""
        self.sender = (sender or "").strip()
        self.starttls = bool(starttls)
        self.timeout = int(timeout or DEFAULT_TIMEOUT_SECONDS)
        self._transport = transport

    @classmethod
    def from_env(cls, environ=None, transport=None) -> "SmtpChannel":
        env = os.environ if environ is None else environ
        port_raw = (env.get("AMSDP_SMTP_PORT") or "587").strip()
        try:
            port = int(port_raw)
        except ValueError:
            port = 587
        starttls = (env.get("AMSDP_SMTP_STARTTLS") or "true").strip().lower() \
            not in ("0", "false", "no", "off")
        timeout_raw = (env.get("AMSDP_VERIFICATION_TIMEOUT_SECONDS")
                       or str(DEFAULT_TIMEOUT_SECONDS)).strip()
        try:
            timeout = int(timeout_raw)
        except ValueError:
            timeout = DEFAULT_TIMEOUT_SECONDS
        return cls(host=env.get("AMSDP_SMTP_HOST", ""), port=port,
                   username=env.get("AMSDP_SMTP_USERNAME", ""),
                   password=env.get("AMSDP_SMTP_PASSWORD", ""),
                   sender=env.get("AMSDP_SMTP_FROM", ""), starttls=starttls,
                   timeout=timeout, transport=transport)

    def is_configured(self) -> bool:
        return bool(self.host and self.sender)

    def unavailable_reason(self) -> str:
        if not self.host and not self.sender:
            return "smtp_relay_not_configured"
        if not self.host:
            return "smtp_host_missing"
        return "smtp_sender_missing"

    def _message(self, destination: str, code: str, locale: str,
                 purpose: str) -> EmailMessage:
        message = EmailMessage()
        message["From"] = self.sender
        message["To"] = destination
        if locale == "bn":
            message["Subject"] = "AMSDP যাচাইকরণ কোড"
            message.set_content(
                "আপনার যাচাইকরণ কোড: " + code + "\n"
                "কোডটি কারও সাথে শেয়ার করবেন না।\n")
        else:
            message["Subject"] = "AMSDP verification code"
            message.set_content(
                "Your verification code is: " + code + "\n"
                "Do not share this code with anyone.\n")
        message["X-AMSDP-Purpose"] = purpose[:60]
        return message

    def _send_over_smtp(self, message: EmailMessage) -> str:
        with smtplib.SMTP(self.host, self.port, timeout=self.timeout) as server:
            if self.starttls:
                server.starttls()
            if self.username and self.password:
                server.login(self.username, self.password)
            server.send_message(message)
        return f"smtp-{uuid.uuid4().hex[:12]}"

    def send(self, *, destination: str, code: str, locale: str = "en",
             purpose: str = "registration") -> DeliveryResult:
        if not self.is_configured():
            return DeliveryResult(ok=False, channel=self.name,
                                  error=self.unavailable_reason())
        if not destination or not code:
            return DeliveryResult(ok=False, channel=self.name,
                                  error="missing destination or code")
        message = self._message(destination, code, locale, purpose)
        transport = self._transport or self._send_over_smtp
        try:
            reference = transport(message)
        except Exception as exc:                      # an adapter never raises
            # The type only: an SMTP error string can echo the recipient.
            logger.warning("verification smtp delivery failed (%s)",
                           type(exc).__name__)
            return DeliveryResult(ok=False, channel=self.name,
                                  error=type(exc).__name__, retryable=True)
        return DeliveryResult(ok=True, channel=self.name,
                              provider_reference=str(reference or ""))


class HttpApiSmsChannel(VerificationChannel):
    """The SMS gateway slot — **no adapter is registered in this build**.

    `POB-15` leaves the SMS provider open (coverage, reliability, pricing,
    sender-ID, support).  A gateway contract cannot be written without choosing
    one, so this class states the absence instead of guessing: it is never
    configured and :func:`resolve_channel` refuses to select it.
    """

    name = CHANNEL_HTTP_API
    destination_kind = "mobile"

    def is_configured(self) -> bool:
        return False

    def unavailable_reason(self) -> str:
        return "sms_provider_not_selected"

    def send(self, *, destination: str, code: str, locale: str = "en",
             purpose: str = "registration") -> DeliveryResult:
        return DeliveryResult(ok=False, channel=self.name,
                              error="sms_provider_not_selected")


def _env(environ=None) -> dict:
    return os.environ if environ is None else environ


def configured_channel_name(environ=None) -> str:
    """The channel named by configuration (default ``disabled``)."""
    raw = (_env(environ).get("AMSDP_VERIFICATION_CHANNEL") or "").strip().lower()
    return raw or DEFAULT_CHANNEL


def environment_mode(environ=None) -> str:
    """``development`` only where ``AMSDP_ENV`` says so; anything else is not."""
    return (_env(environ).get("AMSDP_ENV") or "production").strip().lower()


def ttl_minutes(environ=None) -> int:
    raw = (_env(environ).get("AMSDP_VERIFICATION_TTL_MINUTES")
           or str(DEFAULT_TTL_MINUTES)).strip()
    try:
        value = int(raw)
    except ValueError:
        return DEFAULT_TTL_MINUTES
    return value if value > 0 else DEFAULT_TTL_MINUTES


def resolve_channel(environ=None, *, transport=None) -> VerificationChannel:
    """Return the configured channel or raise :class:`ChannelConfigError`.

    A request never chooses its channel (Architecture §I.3): this function reads
    configuration only.
    """
    name = configured_channel_name(environ)
    if name == CHANNEL_DISABLED:
        return DisabledChannel()
    if name == CHANNEL_CONSOLE:
        if environment_mode(environ) != "development":
            raise ChannelConfigError(
                "the console verification channel is development-only; "
                "AMSDP_ENV must be 'development' for it to start")
        return ConsoleChannel()
    if name == CHANNEL_SMTP:
        channel = SmtpChannel.from_env(environ, transport=transport)
        if not channel.is_configured():
            raise ChannelConfigError(
                "AMSDP_VERIFICATION_CHANNEL=smtp requires AMSDP_SMTP_HOST and "
                "AMSDP_SMTP_FROM")
        return channel
    if name == CHANNEL_HTTP_API:
        raise ChannelConfigError(
            "the http_api SMS channel has no adapter in this build; SMS "
            "provider selection is open (POB-15)")
    raise ChannelConfigError(
        f"unknown verification channel {name!r}; expected one of "
        f"{', '.join(KNOWN_CHANNELS)}")


def assert_channel_coherent(environ=None) -> None:
    """Startup check (Architecture §I.3): refuse to start rather than fail per request."""
    resolve_channel(environ)


def channel_status(environ=None) -> dict:
    """Non-secret, non-disclosing description of the verification channel.

    Never raises: an incoherent configuration is reported as not configured with
    its reason, so a screen can say plainly that no message will be sent.
    """
    name = configured_channel_name(environ)
    try:
        channel = resolve_channel(environ)
        configured = channel.is_configured()
        reason = "" if configured else channel.unavailable_reason()
        destination_kind = channel.destination_kind
    except ChannelConfigError as exc:
        configured = False
        reason = str(exc)
        destination_kind = ""
    return {
        "channel": name,
        "configured": configured,
        "reason": reason,
        "destination_kind": destination_kind,
        "ttl_minutes": ttl_minutes(environ),
        "preferred_channel": PREFERRED_CHANNEL,
        "mvp_alternative": MVP_ALTERNATIVE,
    }
