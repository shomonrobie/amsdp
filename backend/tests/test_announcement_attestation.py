"""R-2 (decision O-1) — the facility language as a server-minted assertion.

``queue_announcement_deliveries.language`` used to hold the *terminal's* account of
what it spoke. R-2 makes it hold the **facility's resolved language**, and the
mechanism is one signed artefact:

``organization`` mints it (beside ``GET /api/v1/orgs/{id}/announcement-pack``),
``queuing`` verifies it (on the announcement claim) and records what it proves.

This module is **pure**: no database, no FastAPI client, no queue row. It pins what
an assertion says, every way one can fail, and the two properties that make it safe
to hand a browser — it cannot be *created* by a client, and it cannot be *substituted*
for an access token (or the reverse). The DB half — that the claim records the
verified language and nothing else — is ``queuing/tests/test_queue.py``
(``TestAnnouncementLanguageAuthority``).

Run: ``cd backend && python -m pytest tests/test_announcement_attestation.py -q``
"""

import time

import jwt
import pytest

from common import announcement_attestation as attestation
from common import announcement_language as vocabulary
from common import auth as auth_module

ORG = "r2-org-0001"
OTHER_ORG = "r2-org-0002"
SECRET = attestation.JWT_SECRET
ALGO = attestation.JWT_ALGORITHM


def hand_minted(**overrides):
    """A token signed with the *real* secret but carrying claims *we* chose.

    Used to prove the verifier checks the claims it documents rather than trusting
    whatever the signer happens to emit. Nothing here is a shortcut around the
    signature: these are the same secret and algorithm ``mint`` uses.
    """
    now = int(time.time())
    claims = {"iss": attestation.ISSUER, "aud": attestation.AUDIENCE,
              "org": ORG, "lang": "bn", "iat": now,
              "exp": now + attestation.TTL_SECONDS}
    claims.update(overrides)
    return jwt.encode(claims, SECRET, algorithm=ALGO)


def claims_of(token):
    """The payload of *token*, read without re-checking what ``verify`` checks."""
    return jwt.decode(token, SECRET, algorithms=[ALGO], options={
        "verify_aud": False, "verify_exp": False, "verify_iss": False})


# ---------------------------------------------------------------------------
# 1. What an assertion says
# ---------------------------------------------------------------------------

def test_a_minted_assertion_verifies_for_the_organisation_it_names():
    for language in vocabulary.LANGUAGES:
        token = attestation.mint(ORG, language)
        assert attestation.verify(token, ORG) == (language, "")


def test_an_assertion_carries_exactly_the_documented_claims():
    claims = claims_of(attestation.mint(ORG, "bn"))

    assert set(claims) == set(attestation.REQUIRED_CLAIMS)
    assert claims["iss"] == "organization"
    assert claims["aud"] == "queuing.announcement"
    assert claims["org"] == ORG
    assert claims["lang"] == "bn"
    # One 15-minute consultation slot, measured from one instant: no caller can
    # widen the window, because `mint` takes no TTL argument.
    assert claims["exp"] - claims["iat"] == attestation.TTL_SECONDS == 900
    # No `sub`: an attestation can never be replayed as a staff access token,
    # because `get_current_user` resolves the caller from `sub`.
    assert "sub" not in claims


def test_the_organisation_id_is_trimmed_not_invented():
    token = attestation.mint("  " + ORG + "  ", "en")
    assert attestation.verify(token, ORG) == ("en", "")


def test_minting_refuses_to_sign_what_it_cannot_vouch_for():
    # No organisation: there is nothing to name, so there is nothing to sign.
    assert attestation.mint("", "bn") == ""
    assert attestation.mint("   ", "bn") == ""
    assert attestation.mint(None, "bn") == ""
    # A language outside the vocabulary can never be resolved, so it is never
    # asserted — the drop-to-"" rule survives on the signing side too.
    for language in ("fr", "EN", "en-US", "english", "", None, 7):
        assert attestation.mint(ORG, language) == "", f"minted {language!r}"


# ---------------------------------------------------------------------------
# 2. Every way it can fail, named
# ---------------------------------------------------------------------------

def test_absence_is_reported_as_missing_rather_than_a_failure():
    for absent in ("", "   ", None, 7, 3.5, True, b"token", [], {}):
        assert attestation.verify(absent, ORG) == ("", "missing"), repr(absent)


def test_a_tampered_signature_is_rejected():
    token = attestation.mint(ORG, "bn")
    tampered = token[:-3] + ("abc" if token[-3:] != "abc" else "xyz")
    assert attestation.verify(tampered, ORG) == ("", "rejected")
    # A genuine payload with another token's signature is rejected too: the
    # signature covers the claims, so splicing them cannot work.
    honest = attestation.mint(ORG, "en").split(".")
    forged = ".".join([honest[0], honest[1], token.split(".")[2]])
    assert attestation.verify(forged, ORG) == ("", "rejected")


def test_a_token_signed_with_another_secret_is_rejected():
    now = int(time.time())
    forged = jwt.encode({"iss": attestation.ISSUER, "aud": attestation.AUDIENCE,
                         "org": ORG, "lang": "en", "iat": now,
                         "exp": now + 900}, "not-the-platform-secret",
                        algorithm=ALGO)
    assert attestation.verify(forged, ORG) == ("", "rejected")


def test_another_audience_is_rejected():
    # A staff access token carries no `aud` at all; another service's artefact
    # must not be accepted merely because it is signed with the same secret.
    assert attestation.verify(hand_minted(aud="queuing.other"), ORG) == ("", "rejected")
    assert attestation.verify(hand_minted(aud=["queuing.other"]), ORG) == ("", "rejected")
    assert attestation.verify(hand_minted(aud=None), ORG) == ("", "rejected")
    # The documented audience, as a list, is still the documented audience.
    assert attestation.verify(hand_minted(aud=[attestation.AUDIENCE]), ORG) == ("bn", "")


def test_another_issuer_is_rejected():
    assert attestation.verify(hand_minted(iss="identity"), ORG) == ("", "rejected")
    assert attestation.verify(hand_minted(iss=""), ORG) == ("", "rejected")


def test_a_language_outside_the_vocabulary_is_rejected_not_recorded():
    # The signer is expected to emit only declared languages; the verifier does not
    # take that on trust, because a recorded language must be one the configuration
    # layer could have produced.
    for language in ("fr", "EN", "en-US", "bn,en", "", None, 1, True):
        assert attestation.verify(hand_minted(lang=language), ORG) == \
            ("", "rejected"), f"accepted {language!r}"


def test_a_missing_required_claim_is_rejected():
    now = int(time.time())
    for claim in attestation.REQUIRED_CLAIMS:
        claims = {"iss": attestation.ISSUER, "aud": attestation.AUDIENCE,
                  "org": ORG, "lang": "bn", "iat": now, "exp": now + 900}
        claims.pop(claim)
        token = jwt.encode(claims, SECRET, algorithm=ALGO)
        assert attestation.verify(token, ORG) == ("", "rejected"), claim


def test_an_expired_assertion_is_reported_as_expired():
    stale = attestation.mint(ORG, "bn",
                             issued_at=time.time() - attestation.TTL_SECONDS - 60)
    assert attestation.verify(stale, ORG) == ("", "expired")


def test_the_boundary_is_inclusive_and_an_earlier_instant_still_verifies():
    issued = 1_800_000_000
    token = attestation.mint(ORG, "bn", issued_at=issued)
    expires = issued + attestation.TTL_SECONDS
    assert attestation.verify(token, ORG, now=expires - 1) == ("bn", "")
    # `now == exp` is expired: an assertion is valid *until* its expiry, not at it.
    assert attestation.verify(token, ORG, now=expires) == ("", "expired")


def test_an_assertion_for_another_organisation_is_a_tenant_mismatch():
    token = attestation.mint(OTHER_ORG, "en")
    assert attestation.verify(token, ORG) == ("", "org_mismatch")
    assert attestation.verify(token, OTHER_ORG) == ("en", "")


def test_an_over_long_value_is_refused_before_it_is_parsed():
    padded = attestation.mint(ORG, "bn") + "x" * attestation.MAX_ATTESTATION_LENGTH
    assert attestation.verify(padded, ORG) == ("", "rejected")


def test_every_reported_reason_is_declared():
    observed = {
        attestation.verify("", ORG)[1],
        attestation.verify("x.y.z", ORG)[1],
        attestation.verify(attestation.mint(ORG, "bn", issued_at=0), ORG)[1],
        attestation.verify(attestation.mint(OTHER_ORG, "bn"), ORG)[1],
    }
    assert observed == set(attestation.REASONS), observed


# ---------------------------------------------------------------------------
# 3. It never raises, and it is not a credential
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("junk", [
    "", " ", ".", "..", "...", "a.b.c", "eyJhbGciOiJIUzI1NiJ9", "null", "[]",
    "eyJhbGciOiJub25lIn0.eyJpc3MiOiJvcmdhbml6YXRpb24ifQ.", "%00", "\n\t",
    "0" * 4096, "x" * 4097,
])
def test_no_input_makes_verification_raise(junk):
    language, reason = attestation.verify(junk, ORG)
    assert language == ""
    assert reason in attestation.REASONS


def test_a_staff_access_token_cannot_be_used_as_an_assertion():
    # The shape the identity service mints, signed with the same secret.
    access = jwt.encode({"sub": "staff-1", "org": ORG, "branch": "br-1",
                         "role": "receptionist",
                         "exp": int(time.time()) + 3600}, SECRET, algorithm=ALGO)
    assert attestation.verify(access, ORG) == ("", "rejected")


def test_the_assertion_reuses_the_platform_secret_rather_than_reading_it_again():
    assert attestation.JWT_SECRET == auth_module._SECRET, (
        "an attestation is verified by a service that did not mint it; a second "
        "secret-resolution rule would silently break every claim")
    assert attestation.JWT_ALGORITHM == auth_module._ALGO == "HS256"
