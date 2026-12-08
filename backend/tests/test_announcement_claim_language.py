"""O-P3A6-14 residual R-1 — an announcement delivery may only name a language
the facility can actually be configured for.  Superseded in part by R-2.

The spoken language is decided by *facility* configuration (O-P3A6-14): the
terminal reads the resolved value from ``GET /api/v1/orgs/{org_id}/announcement-pack``
and never from the operator's UI locale. What remains is the *record*: the
``language`` column of ``queue_announcement_deliveries`` and the
``queue.announcement.requested`` audit event were filled with a client-supplied
string clipped to eight characters, so ``"fr"``, ``"english"`` or ``"EN"`` could
reach the append-only trail even though ``voice_pack_policy.LANGUAGES`` can never
produce them.

R-1 narrowed that. **R-2 (decision O-1, Product Owner approval 2026-12-08)** goes
further: the column now records the facility's *resolved* language, taken from a
signed assertion minted by the organisation service, so the client's claim cannot
set the record at all. Section 3 below was rewritten for this and says exactly what
changed; sections 1, 2 and 4 are unchanged, because the vocabulary and the
catalogue they pin are unchanged.

These tests are **pure**: they execute the vocabulary decision and they read the
modules that must not drift from it. They need no database, no FastAPI and no
SQLAlchemy, in keeping with ``backend/organization/tests/test_voice_pack_policy.py``
and the dependency-free runner in ``scripts/que-006-w3-voice-config/``.

The database-backed delivery contract (the ``INSERT``, the audit row and the
``ON CONFLICT`` claim) is covered by ``backend/queuing/tests/test_queue.py``.
"""

import json
import os

from common import announcement_language as shared
from organization import voice_pack_policy as policy

HERE = os.path.dirname(os.path.abspath(__file__))
BACKEND = os.path.dirname(HERE)
REPO = os.path.dirname(BACKEND)


def _read(relative_to_repo):
    with open(os.path.join(REPO, relative_to_repo), encoding="utf-8") as handle:
        return handle.read()


# ---------------------------------------------------------------------------
# 1. The vocabulary decision
# ---------------------------------------------------------------------------

def test_only_a_declared_announcement_language_is_accepted():
    """The two declared languages pass; nothing is coerced into them."""
    assert shared.LANGUAGES == ("bn", "en")
    assert shared.announcement_language("bn") == "bn"
    assert shared.announcement_language("en") == "en"
    # Surrounding whitespace is not a language, but a padded declared value still
    # is one: the value is trimmed, then judged.
    assert shared.announcement_language(" bn ") == "bn"
    assert shared.announcement_language("en\n") == "en"


def test_every_other_value_is_absence_rather_than_a_different_language():
    """An unrecognised value becomes '' — never 'bn', never 'en'."""
    for value in ("fr", "EN", "En", "en-US", "bn-BD", "english", "bangla",
                  "bengali", "xx", "", "   ", "0", "bn,en"):
        assert shared.announcement_language(value) == "", f"accepted {value!r}"
    for value in (None, 0, 1, True, False, [], {}, ("bn",), 3.5):
        assert shared.announcement_language(value) == "", f"accepted {value!r}"


def test_a_supported_value_is_never_mapped_onto_another_supported_value():
    """'bn' does not become 'en' and 'en' does not become 'bn'.

    The distinction matters: ``""`` means *the terminal claimed nothing we can
    record*, whereas a mapped value would put a language into the trail that the
    terminal never spoke.
    """
    assert shared.announcement_language("bn") != "en"
    assert shared.announcement_language("en") != "bn"
    assert shared.announcement_language("fr") == ""
    assert shared.announcement_language("fr") not in shared.LANGUAGES


def test_the_negative_control_old_clipping_would_have_admitted_anything():
    """The defect this change removes, stated as an executable contrast.

    ``_clip(data.language, 8)`` — the behaviour before O-P3A6-14 R-1 — kept any
    short string, so all of the values below would have been written to the
    append-only delivery row and audit event.
    """
    def clipped(value):
        return (value or "").strip()[:8]

    for spoofed in ("fr", "english", "EN", "en-US", "bn-BD", "bangla"):
        assert clipped(spoofed), "the old clip accepted " + spoofed
        assert shared.announcement_language(spoofed) == "", "the fix rejected " + spoofed
    # And the values a real terminal sends are unchanged by the fix.
    for legitimate in ("bn", "en"):
        assert clipped(legitimate) == shared.announcement_language(legitimate)


# ---------------------------------------------------------------------------
# 2. One vocabulary, two services
# ---------------------------------------------------------------------------

def test_the_configuration_layer_and_the_delivery_record_share_one_vocabulary():
    """``voice_pack_policy`` re-exports the shared tuple rather than copying it."""
    assert policy.LANGUAGES == shared.LANGUAGES == ("bn", "en")
    assert policy.LANGUAGES is shared.LANGUAGES, "the tuple is re-exported, not rebuilt"
    assert policy.DEFAULT_LANGUAGE == shared.DEFAULT_LANGUAGE == "bn"


def test_the_vocabulary_is_declared_once_in_the_backend():
    """A second literal in the policy layer would be the drift this guards."""
    declaration = 'LANGUAGES: tuple[str, ...] = ("bn", "en")'
    assert declaration in _read(os.path.join("backend", "common",
                                             "announcement_language.py"))
    assert declaration not in _read(os.path.join("backend", "organization",
                                                 "voice_pack_policy.py")), (
        "voice_pack_policy must import the vocabulary, not declare a copy")


# ---------------------------------------------------------------------------
# 3. The claim never sets the record — R-2 (decision O-1)
# ---------------------------------------------------------------------------
#
# Superseded pre-R-2, deliberately and on the Product Owner's decision: residual R-1
# recorded `announcement_language(claimed_language)`, i.e. the *validated claim*. R-2
# replaced that value with the facility's *resolved* language, verified from a signed
# assertion (`common.announcement_attestation`). The guarantees these three tests
# exist for are unchanged and are re-asserted in the new shape:
#
#   * the raw client string still never reaches the delivery row;
#   * the vocabulary is still the gate (now inside the verifier, not inline here);
#   * the claim and every rejection are still disclosed in the audit event;
#   * there is still exactly one decision, used for both the row and the event.

def test_the_claim_cannot_set_the_recorded_language():
    """The row's language comes from the verified assertion, never the claim."""
    source = _read(os.path.join("backend", "queuing", "announcements.py"))
    assert "from common.announcement_attestation import" in source
    assert "language, attestation_state = verify_language_attestation(" in source
    assert '"language": language,' in source
    assert '"language": _clip(data.language' not in source, (
        "the raw client value must never reach the delivery row")
    # The old coercion is gone: a claim is now disclosed, never converted. If it
    # came back, a terminal could set the facility's language by sending one.
    assert "announcement_language(claimed_language)" not in source, (
        "R-2 records the facility's resolved language; the claim must not be "
        "validated into the row")


def test_the_vocabulary_is_still_the_gate_and_now_lives_in_the_verifier():
    """One vocabulary, applied where the language is accepted."""
    verifier = _read(os.path.join("backend", "common", "announcement_attestation.py"))
    assert "from .announcement_language import announcement_language" in verifier
    assert 'language = announcement_language(claims.get("lang"))' in verifier


def test_a_discarded_claim_and_a_refused_assertion_are_both_disclosed():
    """Append-only: what was claimed, and why nothing could be resolved, are named."""
    source = _read(os.path.join("backend", "queuing", "announcements.py"))
    assert 'audit_after["language_claim"] = claimed_language' in source
    assert "if claimed_language != delivery.language:" in source
    assert 'audit_after["language_attestation"] = attestation_state' in source
    assert "after=audit_after," in source
    assert '"language": delivery.language,' in source, (
        "the audit event reports what was stored")


def test_the_language_is_decided_once_and_reused():
    """One decision, used for the row and the event — not two code paths."""
    source = _read(os.path.join("backend", "queuing", "announcements.py"))
    assert source.count("language, attestation_state = verify_language_attestation(") == 1
    assert source.count("verify_language_attestation(") == 1, (
        "exactly one verification call: a second one would be a second decision")


# ---------------------------------------------------------------------------
# 4. The shipped audio really carries both languages
# ---------------------------------------------------------------------------

def test_the_bundled_catalogue_ships_exactly_the_declared_languages():
    """The built-in fallback can only be honest if both declared locales exist.

    The fallback for a facility with no published pack speaks the *resolved*
    language out of this catalogue (O-P3A6-14), so a declared language with no
    shipped audio would be an announcement in the wrong language.
    """
    catalogue = json.loads(_read(os.path.join("frontend", "public", "audio",
                                              "manifest.json")))
    shipped = sorted(catalogue["catalogue"]["languages"])
    assert shipped == sorted(shared.LANGUAGES)
    assert shared.DEFAULT_LANGUAGE in shipped
