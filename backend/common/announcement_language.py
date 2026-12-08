"""The announcement-language vocabulary, declared once (O-P3A6-14).

Two services need the same two facts:

``organization``
    *resolves* the facility's language from configuration
    (:data:`LANGUAGES` / :data:`DEFAULT_LANGUAGE`, used by
    ``organization.voice_pack_policy.resolve_config``).
``queuing``
    *records* the language the facility resolved, taken from the signed assertion
    the organisation service mints (:func:`announcement_language`, used by
    ``common.announcement_attestation.verify``).  Before R-2 (decision O-1) it
    gated the terminal's own claim instead; the column now holds a resolution, and
    the same vocabulary guards it — one step earlier, at the verifier.

If each service carried its own copy of the tuple, the delivery record could
name a language the configuration layer would never resolve — and the trail
would then be uncheckable against the policy it is supposed to reflect. So the
vocabulary lives here, in ``common``, exactly as
:mod:`common.doctor_directory` holds the doctor-directory policy those same two
services share.

Deliberately dependency-free
----------------------------
``organization.voice_pack_policy`` is the *decision layer* and is proven
without FastAPI, SQLAlchemy or a database
(``scripts/que-006-w3-voice-config/check_voice_config.py``). This module
therefore imports nothing at all: standard library typing only.

Nothing here decides *who* may choose a language, and nothing here resolves the
facility's language. It states only which languages exist, and whether a given
value is one of them.
"""

from __future__ import annotations

#: The only languages a facility may announce in. Mirrors
#: ``voice_pack_policy.LANGUAGES`` (which re-exports this) and the segment ids
#: shipped by ``frontend/public/audio/manifest.json``.
LANGUAGES: tuple[str, ...] = ("bn", "en")

#: The language in force when neither the organisation nor the platform has
#: configured one (``voice_pack_policy.DEFAULT_LANGUAGE``).
DEFAULT_LANGUAGE = "bn"


def announcement_language(value):
    """*value* when it is a declared announcement language, otherwise ``""``.

    O-P3A6-14. Used where a language arrives from **outside** the server: a
    terminal's delivery claim. An unrecognised value is not coerced and not
    mapped onto a supported language — it becomes ``""``, which is what the
    delivery column already means when nothing is known. ``"EN"``, ``"en-US"``,
    ``"fr"``, ``"english"``, ``""``, ``None`` and non-strings are all rejected,
    because accepting any of them would put a value into the append-only
    announcement record that the configuration layer could never produce.

    An empty result is therefore *absence*, never a different language.

    @param value: any candidate
    @returns: ``"bn"``, ``"en"`` or ``""``
    """
    if not isinstance(value, str):
        return ""
    candidate = value.strip()
    return candidate if candidate in LANGUAGES else ""
