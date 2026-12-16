"""VS-12 — provider-independent contact verification and the notification adapter.

Evidence for the slice's five acceptance criteria against PostgreSQL
``amsdp_test``, with the real ``patient`` app and real JWTs:

1. with no channel configured the flow returns an explicit non-success result
   and **no** verification record becomes ``verified``;
2. a verification artefact is single use and expires; a replay is refused and
   audited;
3. an expired artefact cannot be exchanged for a verified state;
4. every adapter implementation is exercised through the same contract suite
   (``verification_channel_contract.VerificationChannelContract``);
5. no verification code, full phone number or full e-mail address appears in any
   log line, challenge row or audit payload.

Nothing here selects or invents a provider: the configured path is driven by the
development ``console`` channel (an in-process sink) and by an injected SMTP
transport — never a network call.
"""

import logging
import json
import uuid
from datetime import datetime, timedelta, timezone

import bcrypt
import pytest
from fastapi.testclient import TestClient
from sqlalchemy.exc import IntegrityError

from amsdp_test_support import (db_session, ensure_org, ensure_user, load_app,
                                purge_org)
from common.database import SessionFactory
from common.models import (AccountVerificationChallenge, AuditEvent,
                           PatientAccount)
from common.verification import (ChannelConfigError, ConsoleChannel,
                                 DisabledChannel, HttpApiSmsChannel,
                                 OWNER_PATIENT, OWNER_STAFF,
                                 PURPOSE_REGISTRATION, STATE_EXPIRED,
                                 STATE_PENDING, STATE_UNVERIFIED,
                                 STATE_VERIFIED, SmtpChannel,
                                 assert_channel_coherent, channel_status,
                                 resolve_channel, state_for)
from common.verification import challenges as challenge_module
from verification_channel_contract import VerificationChannelContract

ORG = "vs12-org"
PASSWORD = "vs12pass123"


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _new_mobile() -> str:
    """A fresh valid BD mobile per test — throttling buckets are per contact."""
    return f"017{uuid.uuid4().int % 10 ** 8:08d}"


def _make_account(*, org_id: str, mobile: str, status: str = "pending_verification",
                  verified_at=None) -> str:
    row = PatientAccount(
        id=str(uuid.uuid4()), organization_id=org_id,
        identifier_kind="mobile", identifier_normalised=mobile,
        password_hash=bcrypt.hashpw(PASSWORD.encode(), bcrypt.gensalt()).decode(),
        contact_verified_at=verified_at, patient_id=None,
        patient_link_confirmed_at=None, patient_link_source=None,
        status=status, token_version=1)
    with db_session() as s:
        s.add(row)
        s.commit()
    return row.id


def _account_row(account_id: str):
    with db_session() as s:
        row = s.query(PatientAccount).filter(
            PatientAccount.id == account_id).first()
        if row is None:
            return None
        return {"status": row.status,
                "contact_verified_at": row.contact_verified_at}


def _challenge_rows(account_id: str):
    with db_session() as s:
        return [{"id": r.id, "state": ("verified" if r.consumed_at else
                                       "superseded" if r.superseded_at else
                                       "live"),
                 "channel": r.channel, "attempts": r.attempts,
                 "code_hash": r.code_hash, "code_salt": r.code_salt,
                 "destination_masked": r.destination_masked,
                 "destination_hash": r.destination_hash,
                 "expires_at": r.expires_at, "consumed_at": r.consumed_at,
                 "superseded_at": r.superseded_at}
                for r in s.query(AccountVerificationChallenge).filter(
                    AccountVerificationChallenge.patient_account_id == account_id
                ).order_by(AccountVerificationChallenge.sent_at).all()]


def _audit_rows(action: str):
    with db_session() as s:
        return [dict(target_id=a.target_id, actor_id=a.actor_id,
                     actor_role=a.actor_role, after=a.after or {},
                     reason=a.reason or "")
                for a in s.query(AuditEvent).filter(
                    AuditEvent.organization_id == ORG,
                    AuditEvent.action == action).all()]


def _use_console(monkeypatch):
    """Point the machinery at the development sink and hand back the sink."""
    sink = []
    monkeypatch.setenv("AMSDP_VERIFICATION_CHANNEL", "console")
    monkeypatch.setenv("AMSDP_ENV", "development")
    monkeypatch.setattr(challenge_module, "resolve_channel",
                        lambda *a, **k: ConsoleChannel(sink=sink))
    return sink


def _start(client, mobile: str, org_id: str = ORG, password: str = PASSWORD):
    return client.post("/api/v1/self/verification/challenges",
                       json={"organization_id": org_id, "mobile": mobile,
                             "password": password})


def _confirm(client, mobile: str, code: str, org_id: str = ORG):
    return client.post("/api/v1/self/verification/challenges/confirm",
                       json={"organization_id": org_id, "mobile": mobile,
                             "code": code})


@pytest.fixture(scope="module")
def client():
    return TestClient(load_app("patient"))


@pytest.fixture(autouse=True)
def _world(client):
    purge_org(ORG)
    ensure_org(ORG)
    yield
    purge_org(ORG)


@pytest.fixture(autouse=True)
def _no_channel_by_default(monkeypatch):
    """Every test starts where the platform actually is: no channel configured."""
    monkeypatch.delenv("AMSDP_VERIFICATION_CHANNEL", raising=False)
    monkeypatch.delenv("AMSDP_SMTP_HOST", raising=False)
    monkeypatch.delenv("AMSDP_SMTP_FROM", raising=False)


def _read_state(account_id: str) -> str:
    """``state_for`` read through its own session — the consumer's own view."""
    session = SessionFactory()
    try:
        return state_for(session, owner_kind=OWNER_PATIENT, owner_id=account_id,
                         purpose=PURPOSE_REGISTRATION)
    finally:
        session.close()


# ---------------------------------------------------------------------------
# 1. No channel configured: explicit non-success, nothing becomes verified
# ---------------------------------------------------------------------------

def test_no_channel_configured_returns_explicit_non_success_and_nothing_is_verified(
        client):
    mobile = _new_mobile()
    account_id = _make_account(org_id=ORG, mobile=mobile)

    status = client.get("/api/v1/verification/channel")
    assert status.status_code == 200, status.text
    body = status.json()
    assert body["channel"] == "disabled"
    assert body["configured"] is False
    assert body["reason"] == "channel_not_configured"
    # POB-15's three separate facts: preferred channel, MVP alternative, and no
    # provider selected.
    assert body["preferred_channel"] == "sms"
    assert body["mvp_alternative"] == "email"
    assert "password" not in status.text.lower()

    r = _start(client, mobile)
    assert r.status_code == 503, r.text
    assert r.json()["detail"] == "CHANNEL_NOT_CONFIGURED"

    # Nothing is verified, nothing is pending, and no challenge row exists.
    row = _account_row(account_id)
    assert row["status"] == "pending_verification"
    assert row["contact_verified_at"] is None
    assert _challenge_rows(account_id) == []

    audits = [a for a in _audit_rows("verification.channel.unavailable")
              if a["target_id"] == account_id]
    assert audits, "the unavailable channel is recorded, not swallowed"
    assert audits[0]["after"]["reason"] == "channel_not_configured"
    assert audits[0]["after"]["state"] == STATE_UNVERIFIED

    # With nothing issued there is nothing to confirm.
    c = _confirm(client, mobile, "123456")
    assert c.status_code == 400, c.text
    assert c.json()["detail"] == "INVALID_CODE"
    assert _account_row(account_id)["contact_verified_at"] is None


# ---------------------------------------------------------------------------
# 2. Single use; a replay is refused and audited
# ---------------------------------------------------------------------------

def test_a_code_is_single_use_and_a_replay_is_refused_and_audited(client,
                                                                 monkeypatch):
    sink = _use_console(monkeypatch)
    mobile = _new_mobile()
    account_id = _make_account(org_id=ORG, mobile=mobile)

    started = _start(client, mobile)
    assert started.status_code == 202, started.text
    body = started.json()
    assert body["state"] == STATE_PENDING
    assert body["channel"] == "console"
    assert body["destination_masked"] == mobile[:3] + "****" + mobile[-4:]
    assert mobile not in started.text
    assert len(sink) == 1
    code = sink[0]["code"]
    assert len(code) == 6 and code.isdigit()

    rows = _challenge_rows(account_id)
    assert len(rows) == 1
    assert rows[0]["state"] == "live"
    # The code is stored hashed with a per-challenge salt, never in clear.
    assert rows[0]["code_hash"] != code
    assert len(rows[0]["code_hash"]) == 64
    assert len(rows[0]["code_salt"]) == 32
    assert rows[0]["destination_hash"] != mobile
    assert mobile not in rows[0]["destination_masked"]
    assert _read_state(account_id) == STATE_PENDING

    # A wrong code is a uniform refusal and costs an attempt.
    wrong = "000000" if code != "000000" else "111111"
    bad = _confirm(client, mobile, wrong)
    assert bad.status_code == 400, bad.text
    assert bad.json()["detail"] == "INVALID_CODE"
    assert _challenge_rows(account_id)[0]["attempts"] == 1
    assert _account_row(account_id)["contact_verified_at"] is None

    ok = _confirm(client, mobile, code)
    assert ok.status_code == 200, ok.text
    assert ok.json()["state"] == STATE_VERIFIED
    assert ok.json()["account_status"] == "pending_patient_link"
    verified_at = _account_row(account_id)["contact_verified_at"]
    assert verified_at is not None
    assert _challenge_rows(account_id)[0]["state"] == "verified"

    # The same code cannot be exchanged twice.
    replay = _confirm(client, mobile, code)
    assert replay.status_code == 409, replay.text
    assert replay.json()["detail"] == "CHALLENGE_ALREADY_CONSUMED"
    assert _account_row(account_id)["contact_verified_at"] == verified_at
    refusals = [a for a in _audit_rows("verification.confirm.refused")
                if a["after"].get("reason") == "challenge_already_consumed"
                and a["target_id"] == rows[0]["id"]]
    assert refusals, "the replay is recorded in the audit trail"
    assert refusals[0]["after"]["destination_masked"] == body["destination_masked"]
    verified_rows = [a for a in _audit_rows("verification.confirm.verified")
                     if a["target_id"] == rows[0]["id"]]
    assert len(verified_rows) == 1


# ---------------------------------------------------------------------------
# 3. An expired artefact cannot be exchanged for a verified state
# ---------------------------------------------------------------------------

def test_an_expired_challenge_cannot_be_exchanged_for_verified(client,
                                                               monkeypatch):
    sink = _use_console(monkeypatch)
    mobile = _new_mobile()
    account_id = _make_account(org_id=ORG, mobile=mobile)

    started = _start(client, mobile)
    assert started.status_code == 202, started.text
    code = sink[0]["code"]
    masked = mobile[:3] + "****" + mobile[-4:]

    # Age the challenge past its TTL (a database fact, not a sleep).
    with db_session() as s:
        row = s.query(AccountVerificationChallenge).filter(
            AccountVerificationChallenge.patient_account_id == account_id).first()
        row.expires_at = datetime.now(timezone.utc) - timedelta(minutes=1)
        s.commit()

    expired = _confirm(client, mobile, code)
    assert expired.status_code == 410, expired.text
    assert expired.json()["detail"] == "CHALLENGE_EXPIRED"
    account = _account_row(account_id)
    assert account["contact_verified_at"] is None
    assert account["status"] == "pending_verification"
    assert _challenge_rows(account_id)[0]["state"] == "live"
    assert _read_state(account_id) == STATE_EXPIRED

    refusals = [a for a in _audit_rows("verification.confirm.refused")
                if a["after"].get("reason") == "challenge_expired"]
    assert refusals and refusals[0]["after"]["state"] == STATE_EXPIRED
    assert not [a for a in _audit_rows("verification.confirm.verified")
                if a["after"].get("destination_masked") == masked]


# ---------------------------------------------------------------------------
# No enumeration of registered contacts
# ---------------------------------------------------------------------------

def test_an_unknown_contact_and_a_wrong_password_answer_identically(client,
                                                                    monkeypatch):
    _use_console(monkeypatch)
    known = _new_mobile()
    _make_account(org_id=ORG, mobile=known)
    unknown = _new_mobile()

    a = _start(client, unknown)
    b = _start(client, known, password="wrong-password")
    assert a.status_code == b.status_code == 401, (a.text, b.text)
    assert a.json()["detail"] == b.json()["detail"] == "invalid credentials"

    # Confirmation is uniform too: an unknown contact and a wrong code read the
    # same, so neither route says whether a number is registered here.
    c = _confirm(client, unknown, "123456")
    d = _confirm(client, known, "123456")
    assert c.status_code == d.status_code == 400, (c.text, d.text)
    assert c.json()["detail"] == d.json()["detail"] == "INVALID_CODE"


# ---------------------------------------------------------------------------
# Attempts are bounded
# ---------------------------------------------------------------------------

def test_attempts_are_bounded_then_the_challenge_refuses(client, monkeypatch):
    sink = _use_console(monkeypatch)
    mobile = _new_mobile()
    account_id = _make_account(org_id=ORG, mobile=mobile)
    assert _start(client, mobile).status_code == 202
    code = sink[0]["code"]
    wrong = "000000" if code != "000000" else "111111"

    for attempt in range(1, 6):
        r = _confirm(client, mobile, wrong)
        assert r.status_code == 400, (attempt, r.text)
        assert _challenge_rows(account_id)[0]["attempts"] == attempt

    exhausted = _confirm(client, mobile, wrong)
    assert exhausted.status_code == 429, exhausted.text
    assert exhausted.json()["detail"] == "CHALLENGE_ATTEMPTS_EXCEEDED"
    # Even the delivered code is no longer exchangeable: the budget is spent.
    after = _confirm(client, mobile, code)
    assert after.status_code == 429, after.text
    assert _account_row(account_id)["contact_verified_at"] is None


# ---------------------------------------------------------------------------
# Resend supersedes; a superseded challenge is expired
# ---------------------------------------------------------------------------

def test_a_resend_supersedes_the_previous_challenge(client, monkeypatch):
    sink = _use_console(monkeypatch)
    mobile = _new_mobile()
    account_id = _make_account(org_id=ORG, mobile=mobile)

    assert _start(client, mobile).status_code == 202
    assert _start(client, mobile).status_code == 202
    first_code, second_code = sink[0]["code"], sink[1]["code"]

    rows = _challenge_rows(account_id)
    assert [r["state"] for r in rows] == ["superseded", "live"]

    # The superseded code is stale: it is not the latest challenge's code.
    stale = _confirm(client, mobile, first_code)
    assert stale.status_code == 400, stale.text

    # A superseded challenge that is looked at directly answers expired (410).
    with db_session() as s:
        row = s.query(AccountVerificationChallenge).filter(
            AccountVerificationChallenge.patient_account_id == account_id
        ).order_by(AccountVerificationChallenge.sent_at.desc()).first()
        row.superseded_at = datetime.now(timezone.utc)
        s.commit()
    gone = _confirm(client, mobile, second_code)
    assert gone.status_code == 410, gone.text
    assert gone.json()["detail"] == "CHALLENGE_EXPIRED"
    assert _account_row(account_id)["contact_verified_at"] is None


# ---------------------------------------------------------------------------
# Abuse protection: per-contact throttling on issue
# ---------------------------------------------------------------------------

def test_throttling_refuses_the_fourth_request_and_audits_it(client,
                                                             monkeypatch):
    _use_console(monkeypatch)
    mobile = _new_mobile()
    account_id = _make_account(org_id=ORG, mobile=mobile)

    for _ in range(3):
        assert _start(client, mobile).status_code == 202
    refused = _start(client, mobile)
    assert refused.status_code == 429, refused.text
    assert refused.json()["detail"] == "RATE_LIMITED"
    assert len(_challenge_rows(account_id)) == 3
    throttled = [a for a in _audit_rows("verification.confirm.refused")
                 if a["after"].get("reason") == "rate_limited"]
    assert throttled and throttled[0]["after"]["stage"] == "issue"


# ---------------------------------------------------------------------------
# 5. No code, no full destination in any log line, challenge row or audit row
# ---------------------------------------------------------------------------

def test_no_code_or_full_contact_appears_in_logs_challenges_or_audit(
        client, monkeypatch, caplog):
    sink = _use_console(monkeypatch)
    mobile = _new_mobile()
    account_id = _make_account(org_id=ORG, mobile=mobile)
    masked = mobile[:3] + "****" + mobile[-4:]

    with caplog.at_level(logging.DEBUG):
        assert _start(client, mobile).status_code == 202
        code = sink[0]["code"]
        assert _confirm(client, mobile, code).status_code == 200
        assert _confirm(client, mobile, code).status_code == 409

    for record in caplog.records:
        line = record.getMessage()
        assert code not in line, line
        assert mobile not in line, line

    rows = _challenge_rows(account_id)
    assert rows[0]["destination_masked"] == masked
    assert mobile not in repr(rows)
    assert code not in repr(rows)

    for action in ("verification.challenge.issued", "verification.confirm.verified",
                   "verification.confirm.refused"):
        for audit in _audit_rows(action):
            payload = json.dumps(audit["after"], default=str) + audit["reason"]
            assert mobile not in payload, (action, payload)
            assert code not in payload, (action, payload)


# ---------------------------------------------------------------------------
# The database enforces the two ownership facts
# ---------------------------------------------------------------------------

def test_the_database_enforces_one_owner_and_one_live_challenge(client):
    mobile = _new_mobile()
    account_id = _make_account(org_id=ORG, mobile=mobile)
    now = datetime.now(timezone.utc)

    def row(**overrides):
        base = dict(id=str(uuid.uuid4()), owner_kind=OWNER_PATIENT,
                    patient_account_id=account_id, organization_id=ORG,
                    purpose=PURPOSE_REGISTRATION, channel="console",
                    destination_masked="017****0000",
                    destination_hash="h" * 64, code_hash="c" * 64,
                    code_salt="s" * 32, attempts=0, max_attempts=5,
                    sent_at=now, expires_at=now + timedelta(minutes=5))
        base.update(overrides)
        return AccountVerificationChallenge(**base)

    # Exactly one owner column, matching owner_kind — a CHECK, not a convention.
    with db_session() as s:
        s.add(row(owner_kind=OWNER_PATIENT, patient_account_id=None))
        with pytest.raises(IntegrityError):
            s.commit()
        s.rollback()

    # One live challenge per (owner namespace, owner, purpose).
    with db_session() as s:
        s.add(row())
        s.commit()
    with db_session() as s:
        s.add(row())
        with pytest.raises(IntegrityError):
            s.commit()
        s.rollback()


# ---------------------------------------------------------------------------
# One state machine, two owner namespaces
# ---------------------------------------------------------------------------

def test_a_staff_owned_challenge_runs_through_the_same_state_machine():
    staff_id = ensure_user("vs12_staff", "doctor", ORG)
    sink = []
    channel = ConsoleChannel(sink=sink)
    session = SessionFactory()
    try:
        issued = challenge_module.issue_challenge(
            session, owner_kind=OWNER_STAFF, owner_id=staff_id,
            organization_id=ORG, purpose=PURPOSE_REGISTRATION,
            destination="staff@example.test", channel=channel, service="identity")
        session.commit()
        assert issued.state == STATE_PENDING
        assert issued.destination_masked == "s***@e***.test"
        code = sink[0]["code"]
        wrong_code = "000000" if code != "000000" else "111111"

        wrong = challenge_module.confirm_challenge(
            session, owner_kind=OWNER_STAFF, owner_id=staff_id,
            organization_id=ORG, purpose=PURPOSE_REGISTRATION, code=wrong_code,
            current_destination="staff@example.test", service="identity")
        session.commit()
        assert wrong.status_code == 400

        done = challenge_module.confirm_challenge(
            session, owner_kind=OWNER_STAFF, owner_id=staff_id,
            organization_id=ORG, purpose=PURPOSE_REGISTRATION, code=code,
            current_destination="STAFF@Example.test", service="identity")
        session.commit()
        assert done.state == STATE_VERIFIED
        # The e-mail hash is case-insensitive, like the normaliser it uses.
        assert state_for(session, owner_kind=OWNER_STAFF, owner_id=staff_id,
                         purpose=PURPOSE_REGISTRATION) == STATE_VERIFIED
    finally:
        session.close()


# ---------------------------------------------------------------------------
# Configuration: chosen by configuration, coherent at startup, never guessed
# ---------------------------------------------------------------------------

def test_the_channel_is_chosen_by_configuration_and_refuses_to_start_when_incoherent():
    # The default is "no channel".
    assert isinstance(resolve_channel({}), DisabledChannel)
    assert isinstance(resolve_channel({"AMSDP_VERIFICATION_CHANNEL": "disabled"}),
                      DisabledChannel)

    # Console is development-only: anywhere else it refuses to start.
    with pytest.raises(ChannelConfigError):
        resolve_channel({"AMSDP_VERIFICATION_CHANNEL": "console"})
    assert isinstance(
        resolve_channel({"AMSDP_VERIFICATION_CHANNEL": "console",
                         "AMSDP_ENV": "development"}), ConsoleChannel)

    # smtp without a relay is incoherent; with one it is configured.
    with pytest.raises(ChannelConfigError):
        resolve_channel({"AMSDP_VERIFICATION_CHANNEL": "smtp"})
    smtp = resolve_channel({"AMSDP_VERIFICATION_CHANNEL": "smtp",
                            "AMSDP_SMTP_HOST": "relay.example.test",
                            "AMSDP_SMTP_FROM": "no-reply@example.test"})
    assert isinstance(smtp, SmtpChannel) and smtp.is_configured()

    # The SMS gateway slot has no adapter: selection is open (POB-15).
    with pytest.raises(ChannelConfigError):
        resolve_channel({"AMSDP_VERIFICATION_CHANNEL": "http_api",
                         "AMSDP_SMS_API_KEY": "not-a-real-key"})
    with pytest.raises(ChannelConfigError):
        resolve_channel({"AMSDP_VERIFICATION_CHANNEL": "carrier-pigeon"})
    with pytest.raises(ChannelConfigError):
        assert_channel_coherent({"AMSDP_VERIFICATION_CHANNEL": "http_api"})

    # The status route reports the misconfiguration instead of raising.
    status = channel_status({"AMSDP_VERIFICATION_CHANNEL": "http_api"})
    assert status["configured"] is False
    assert "POB-15" in status["reason"]
    assert status["channel"] == "http_api"


# ---------------------------------------------------------------------------
# 4. Every adapter implementation runs the same contract suite (P7.4)
# ---------------------------------------------------------------------------

class TestDisabledChannelContract(VerificationChannelContract):
    expect_configured = False

    def channel(self):
        return DisabledChannel()


class TestConsoleChannelContract(VerificationChannelContract):
    expect_configured = True

    def channel(self):
        return ConsoleChannel()


class TestSmtpChannelUnconfiguredContract(VerificationChannelContract):
    expect_configured = False
    sample_destination = "patient@example.com"

    def channel(self):
        return SmtpChannel(host="", sender="")


class TestSmtpChannelConfiguredContract(VerificationChannelContract):
    """The MVP alternative, exercised through an injected transport — no network."""

    expect_configured = True
    sample_destination = "patient@example.com"

    def channel(self):
        self.sent = []
        return SmtpChannel(host="relay.example.test", sender="no-reply@example.test",
                           transport=lambda message: (self.sent.append(message)
                                                      or "smtp-test-1"))


class TestHttpApiSmsChannelContract(VerificationChannelContract):
    """The declared SMS slot: never configured until a provider is selected."""

    expect_configured = False
    sample_destination = "01711111111"

    def channel(self):
        return HttpApiSmsChannel()


def test_the_configured_smtp_channel_puts_the_code_only_in_the_message_body():
    sent = []
    channel = SmtpChannel(host="relay.example.test", sender="no-reply@example.test",
                          transport=lambda message: (sent.append(message)
                                                     or "smtp-test-1"))
    result = channel.send(destination="patient@example.com", code="864209",
                          locale="en", purpose="registration")
    assert result.ok and result.provider_reference == "smtp-test-1"
    assert len(sent) == 1
    message = sent[0]
    assert message["To"] == "patient@example.com"
    assert "864209" in message.get_content()
    # A refused transport is reported, never raised, and never echoes the address.
    failing = SmtpChannel(host="relay.example.test", sender="no-reply@example.test",
                          transport=_raise_smtp_error)
    refused = failing.send(destination="patient@example.com", code="864209")
    assert refused.ok is False and refused.retryable is True
    assert refused.error == "SMTPRecipientsRefused"


class SMTPRecipientsRefused(Exception):
    """A transport failure shaped like the one a real relay raises."""


def _raise_smtp_error(message):
    raise SMTPRecipientsRefused("554 <patient@example.com> refused")
