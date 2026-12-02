"""D-4 — every demonstration credential is validated *before* a session opens.

The seed used to resolve a password where it used it, inside ``_seed_staff``: a
missing or unusable value was discovered after the earlier accounts had been
hashed and added to the session.  ``seed()`` now calls
:func:`seed_demo.validate_configuration` before ``SessionFactory()``, and these
tests pin that **order**, not just the message: each one replaces
``SessionFactory`` with a callable that fails the test if it is ever reached, so a
regression that moved the check back inside the transaction cannot pass.

Nothing here needs a database.  The three test-safety keys are set to a described
SQLite target purely so that ``seed()`` clears the F-2 guard and reaches the
credential gate — the gate is the subject.  The module therefore carries no
``seed`` marker: it never opens a session and never writes a row.
"""
import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import pytest

from common import test_safety
from seed import seed_demo

ACCOUNTS = len(seed_demo.DEMO_STAFF)

#: A DSN that is described, never opened.  ``describe`` is string parsing, so no
#: file is created and no database is contacted.
SCRATCH_DSN = "sqlite:///" + os.path.join(
    tempfile.gettempdir(), "amsdp-seed-preflight-scratch.db").replace("\\", "/")


def _keys(monkeypatch):
    """Satisfy the F-2 guard, then clear every demo-password key."""
    described = test_safety.describe(SCRATCH_DSN)
    monkeypatch.setenv("AMSDP_DATABASE_URL", SCRATCH_DSN)
    monkeypatch.setenv(test_safety.ENV_MODE, "seed")
    monkeypatch.setenv(test_safety.ENV_TARGET, described["target"])
    monkeypatch.setenv(test_safety.ENV_CONFIRM, described["database"])
    monkeypatch.delenv("AMSDP_ENV", raising=False)
    for name in [name for name in os.environ
                 if name == "AMSDP_DEMO_PASSWORD"
                 or name.startswith("AMSDP_DEMO_PASSWORD_")]:
        monkeypatch.delenv(name, raising=False)


def _forbid_session(monkeypatch):
    """A session factory that fails the test if the gate let it through."""
    def _refuse(*args, **kwargs):
        raise AssertionError(
            "seed() opened a session before the credentials were validated")
    monkeypatch.setattr(seed_demo, "SessionFactory", _refuse)


def _refusal(monkeypatch, **overrides):
    """Run ``seed()`` and return the SystemExit message it refused with."""
    _forbid_session(monkeypatch)
    for name, value in overrides.items():
        monkeypatch.setenv(name, value)
    with pytest.raises(SystemExit) as info:
        seed_demo.seed()
    return str(info.value.code)


def test_a_missing_password_is_refused_before_the_session_opens(monkeypatch):
    """No key at all: every account is reported, and nothing is opened."""
    _keys(monkeypatch)
    message = _refusal(monkeypatch)

    assert f"{ACCOUNTS} of {ACCOUNTS} demo account(s)" in message
    assert "have no usable demonstration password" in message
    assert "Nothing was opened and nothing was written" in message
    assert "AMSDP_DEMO_PASSWORD" in message


def test_a_placeholder_password_is_refused_before_the_session_opens(monkeypatch):
    """``replace-me`` is an instruction to edit, not a credential."""
    _keys(monkeypatch)
    message = _refusal(monkeypatch, AMSDP_DEMO_PASSWORD="replace-me")

    assert "a placeholder, not a credential" in message
    assert "Nothing was opened and nothing was written" in message


def test_a_short_password_is_refused_before_the_session_opens(monkeypatch):
    """Below the documented floor (8) the value is not a credential at all."""
    _keys(monkeypatch)
    message = _refusal(monkeypatch, AMSDP_DEMO_PASSWORD="Amsdp20")

    assert f"shorter than {seed_demo.MIN_DEMO_PASSWORD_LENGTH} characters" in message


def test_every_unusable_account_is_named_in_one_refusal(monkeypatch):
    """One run must report all of them: fixing a .env account by account is how
    an operator ends up doing this three times."""
    _keys(monkeypatch)
    first, second = seed_demo.DEMO_STAFF[0]["username"], seed_demo.DEMO_STAFF[1]["username"]
    message = _refusal(
        monkeypatch,
        AMSDP_DEMO_PASSWORD="a-usable-demo-password",
        **{f"AMSDP_DEMO_PASSWORD_{first.upper()}": "replace-me",
           f"AMSDP_DEMO_PASSWORD_{second.upper()}": "short"})

    assert f"2 of {ACCOUNTS} demo account(s)" in message
    assert f"- {first}: a placeholder, not a credential" in message
    assert f"- {second}: shorter than" in message


def test_the_refusal_never_prints_a_configured_password(monkeypatch):
    """The summary names accounts; a credential is never one of the words."""
    _keys(monkeypatch)
    usable = "SharedDemoPassword9"
    message = _refusal(
        monkeypatch,
        AMSDP_DEMO_PASSWORD=usable,
        **{f"AMSDP_DEMO_PASSWORD_{seed_demo.DEMO_STAFF[0]['username'].upper()}":
           "replace-me"})

    assert usable not in message
    assert "replace-me" not in message, "the offending value must not be echoed"


def test_a_complete_configuration_validates_without_opening_a_session(
        monkeypatch, capsys):
    """The positive path: all accounts usable, still no session at that point."""
    _keys(monkeypatch)
    _forbid_session(monkeypatch)
    monkeypatch.setenv("AMSDP_DEMO_PASSWORD", "a-usable-demo-password")

    assert seed_demo.validate_configuration() is True

    out = capsys.readouterr().out
    assert f"Credentials validated: all {ACCOUNTS} demo account(s) usable" in out
    assert "a-usable-demo-password" not in out


def test_the_gate_covers_the_accounts_the_seed_creates():
    """29 distinct accounts: the gate's count is the seed's own list."""
    usernames = [staff["username"] for staff in seed_demo.DEMO_STAFF]
    assert len(usernames) == ACCOUNTS == 29
    assert len(set(usernames)) == ACCOUNTS
