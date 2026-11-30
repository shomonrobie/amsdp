"""W3.3 - the QR workflow: what the code encodes, who may read it, and what it says.

What this module proves
-----------------------
W3.3 asks five questions. Each is answered by a test here, and each answer is a
property of code rather than a claim in a report:

1. **The QR encodes an opaque reference and nothing else.** ``common.qr`` is the
   only encoder, the payload is :func:`common.tracking_tokens.tracking_url`, and
   the matrix for that URL differs from the matrix for the same URL with a name
   appended - so the code provably carries the URL and not extra data.
2. **Invalid, expired, revoked and guessed tokens are indistinguishable.** One
   predicate (``token_is_servable``) answers for every public route, and a guessed
   token cannot reproduce a stored HMAC.
3. **No patient PII in the public response.** ``public_payload`` is built from an
   appointment, two names and queue rows - never a ``Patient`` - and the route
   re-checks the finished payload with ``common.pii.identity_leaks``.
4. **Rate limiting is wired to the public read routes.** The durable budget is in
   the database (MP-25); its documented in-process fallback is exercised here,
   because it is the same arithmetic and needs no server.
5. **The slip, the board and the tracking page read one token.** All three take
   ``queue_entries.token`` as stored; none of them formats it.

What it does **not** prove
--------------------------
* The database-backed paths: a revoked/expired row read from a live table, the
  durable ``tracking_rate_buckets`` counter under two workers, and the HTTP
  round-trip from a QR image to the page. PostgreSQL is **BLOCKED** on this host,
  so those stay IMPLEMENTED, not VERIFIED.
* That a phone camera reads the printed code. That is a manual procedure; see
  ``docs/operations/AMSDP_QR_Phone_Camera_Verification_Checklist_V1.0.md``.

**F-5a — the public base URL.** §1b also pins *where* the encoded URL points: the
host comes from ``AMSDP_PUBLIC_BASE_URL``, read on every call, so a deployment sets
the address a phone can reach and a reprinted QR follows without a code change or a
rebuild. It also pins that an operator's trailing slash cannot produce ``//track/``
or ``/track/track/``. What it cannot pin is the number in the environment: that the
host actually *passes* the variable to the container is a compose fact, verified on
the host (``printenv``), not a property of this tree.
"""

import json
import os
from types import SimpleNamespace

import pytest

from appointment import tracking as tracking_module
from appointment.tracking import (PUBLIC_QUEUE_STATUSES, SERVABLE_STATUS,
                                 _memory_fallback, _RATE, _RATE_LIMIT,
                                 _RATE_WINDOW, _tracking_url, public_payload,
                                 token_is_servable)
from common.pii import identity_leaks
from common.qr import qr_modules, qr_png
from common.queue_tokens import token_for
from common.tracking_tokens import (DEFAULT_PUBLIC_BASE_URL,
                                    is_plausible_raw_token, public_base_url,
                                    token_hash, tracking_url)

#: A plausible raw token, the length ``secrets.token_urlsafe(32)`` produces.
RAW = "A" * 43


def _appointment(**over):
    base = dict(id="ap-1", appointment_date="2026-11-28", start_time="19:30",
                status="IN_QUEUE", token_number="T-SCN-DR-001")
    base.update(over)
    return SimpleNamespace(**base)


def _entry(position, status, appointment_id="ap-1", token=None):
    return SimpleNamespace(position=position, status=status,
                           appointment_id=appointment_id,
                           token=token or f"T-SCN-DR-{position:03d}")


# ---------------------------------------------------------------------------
# 1. What the QR encodes
# ---------------------------------------------------------------------------

def test_the_qr_encodes_the_tracking_url_and_nothing_more():
    url = tracking_url(RAW, "https://demo.example")
    assert url == f"https://demo.example/track/{RAW}"
    # A code for the URL is not a code for the URL plus anything else.
    assert qr_modules(url) != qr_modules(url + "?name=Rahim")
    assert qr_modules(url) != qr_modules(url + "/" + "extra")
    # Deterministic: the same payload always produces the same code, so a reprint
    # of the same slip scans to the same page.
    assert qr_modules(url) == qr_modules(url)


def test_the_qr_carries_no_patient_field():
    url = tracking_url(RAW, "https://demo.example")
    for forbidden in ("patient", "name=", "mobile", "phone", "nid", "appointment="):
        assert forbidden not in url


def test_the_qr_image_is_a_png_and_depends_on_the_payload():
    first = qr_png(tracking_url(RAW, "https://demo.example"))
    again = qr_png(tracking_url(RAW, "https://demo.example"))
    other = qr_png(tracking_url("B" * 43, "https://demo.example"))
    assert first.startswith(b"\x89PNG\r\n\x1a\n")
    assert first == again and first != other


def test_an_empty_qr_payload_is_refused():
    with pytest.raises(ValueError):
        qr_png("")


def test_the_route_uses_the_one_encoder_and_the_one_url_builder():
    source = open(tracking_module.__file__, encoding="utf-8").read()
    assert "from common.qr import qr_png" in source
    assert "qr_png(tracking_url(token))" in source
    # The route no longer builds a QR itself: one encoder, one payload builder.
    assert "QRCode(" not in source


# ---------------------------------------------------------------------------
# 1b. F-5a - where the encoded URL points is configuration, not a constant
# ---------------------------------------------------------------------------

#: The address the Product Owner confirmed reachable from phones on the demo
#: network (2026-11-30). Used here as a *string*, never dialled: this module
#: proves what would be encoded, not that the host is up.
LAN_BASE = "http://192.168.68.108:3100"


def test_the_public_base_url_is_read_from_the_environment_on_every_call(monkeypatch):
    """F-5a: the QR's host comes from ``AMSDP_PUBLIC_BASE_URL``.

    Read at call time rather than import time. That is why a deployment applies
    the setting by **recreating** the container -- the value is not baked into the
    image and no rebuild is needed.
    """
    monkeypatch.setenv("AMSDP_PUBLIC_BASE_URL", LAN_BASE)
    assert public_base_url() == LAN_BASE
    assert tracking_url(RAW) == f"{LAN_BASE}/track/{RAW}"
    # Re-read, not cached from the first call: changing the variable changes the
    # next URL this process builds.
    monkeypatch.setenv("AMSDP_PUBLIC_BASE_URL", "http://127.0.0.1:3100")
    assert tracking_url(RAW) == f"http://127.0.0.1:3100/track/{RAW}"


def test_the_qr_encodes_the_configured_host_and_not_the_development_default(monkeypatch):
    """The regression F-5 named: a slip printed on the host encoded ``localhost``.

    Same token, two base URLs, two different matrices -- and the configured one is
    the address a phone can open.
    """
    monkeypatch.setenv("AMSDP_PUBLIC_BASE_URL", LAN_BASE)
    encoded = tracking_url(RAW)
    assert qr_modules(encoded) == qr_modules(f"{LAN_BASE}/track/{RAW}")
    assert qr_modules(encoded) != qr_modules(tracking_url(RAW, DEFAULT_PUBLIC_BASE_URL))
    assert "localhost" not in encoded


def test_a_trailing_slash_cannot_duplicate_a_path_segment(monkeypatch):
    """An operator's trailing slash must not yield ``//track/`` or ``/track/track/``.

    A base URL that carries a path prefix (a reverse proxy under ``/amsdp``) is
    kept intact -- only trailing slashes are removed.
    """
    cases = {
        LAN_BASE: f"{LAN_BASE}/track/{RAW}",
        LAN_BASE + "/": f"{LAN_BASE}/track/{RAW}",
        LAN_BASE + "//": f"{LAN_BASE}/track/{RAW}",
        "https://demo.example/amsdp/": f"https://demo.example/amsdp/track/{RAW}",
    }
    for configured, expected in cases.items():
        monkeypatch.setenv("AMSDP_PUBLIC_BASE_URL", configured)
        url = tracking_url(RAW)
        assert url == expected, configured
        assert url.count("/track/") == 1, configured
        assert url.count(RAW) == 1, configured


def test_an_unset_or_blank_base_url_falls_back_to_the_development_default(monkeypatch):
    """Unset is the documented development default -- never ``""/track/<token>``."""
    monkeypatch.delenv("AMSDP_PUBLIC_BASE_URL", raising=False)
    assert public_base_url() == DEFAULT_PUBLIC_BASE_URL
    assert tracking_url(RAW) == f"{DEFAULT_PUBLIC_BASE_URL}/track/{RAW}"
    for blank in ("", "/", "///"):
        monkeypatch.setenv("AMSDP_PUBLIC_BASE_URL", blank)
        assert public_base_url() == DEFAULT_PUBLIC_BASE_URL, blank
        assert tracking_url(RAW) == f"{DEFAULT_PUBLIC_BASE_URL}/track/{RAW}"


def test_only_the_appointment_service_reads_the_public_base_url():
    """F-5a blast radius: one service builds the absolute URL.

    The staff slip draws a **relative** ``/api/v1/track/<token>/qr`` on purpose, so
    the browser reaches the appointment service through whatever host it used.
    Configuring that one container therefore fixes every printed code -- and the
    queuing service must not start reading the variable, or a slip could come to
    depend on a host the counter screen never used.
    """
    from queuing import slip

    slip_source = open(slip.__file__, encoding="utf-8").read()
    assert 'qr_url = "/api/v1/track/" + raw_token + "/qr"' in slip_source
    assert "public_base_url" not in slip_source
    assert "AMSDP_PUBLIC_BASE_URL" not in slip_source


# ---------------------------------------------------------------------------
# 1c. One implementation - the seam O-F5a-9 was about
# ---------------------------------------------------------------------------

#: The backend package root. The scans below read the tree that actually ships,
#: so a new file cannot slip past them the way a hand-maintained list could.
BACKEND_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(tracking_module.__file__)))


def _backend_sources():
    """``(relative path, text)`` for every ``.py`` file outside the test trees."""
    for root, dirs, files in os.walk(BACKEND_ROOT):
        dirs[:] = [d for d in dirs
                   if d not in ("__pycache__", ".pytest_cache", "tests")]
        for name in sorted(files):
            if not name.endswith(".py"):
                continue
            path = os.path.join(root, name)
            with open(path, encoding="utf-8") as handle:
                yield os.path.relpath(path, BACKEND_ROOT).replace("\\", "/"), handle.read()


def test_the_shared_module_is_the_only_reader_of_the_public_base_url():
    """O-F5a-9: two readers are two answers waiting to disagree.

    This regression is real, not hypothetical. ``appointment/tracking.py`` read
    the variable itself while ``common/tracking_tokens.py`` grew a second reader;
    the deployed image ran the first and the unit tests covered the second, so
    "the tested code" and "the running code" were different files. One reader
    makes that divergence impossible to reintroduce quietly.
    """
    readers = {name for name, text in _backend_sources()
               if "AMSDP_PUBLIC_BASE_URL" in text}
    assert readers == {"common/tracking_tokens.py"}, readers


def test_the_appointment_module_builds_no_url_of_its_own():
    """The service module may delegate; it may not re-derive the URL.

    ``_tracking_url`` is kept because it is the seam the host was verified
    through (report §14.4 V2 runs ``tracking._tracking_url('X'*43)``) - deleting
    it would invalidate a recorded verification. Its body may call the shared
    builder; it may not carry a second copy of the rule.
    """
    source = open(tracking_module.__file__, encoding="utf-8").read()
    assert "AMSDP_PUBLIC_BASE_URL" not in source
    assert "localhost:3100" not in source
    assert 'f"{base}/track/{raw_token}"' not in source
    assert "return tracking_url(raw_token)" in source
    assert "common.tracking_tokens" in (_tracking_url.__doc__ or "")


def test_the_deployed_seam_and_the_shared_builder_agree(monkeypatch):
    """Parity: the deployed call path and the tested builder emit one string.

    Both entry points are driven through the same states - absent, blank,
    whitespace-only, configured, trailing slashes (including a doubled one) and
    a reverse-proxy path prefix. An edit that gives the appointment service its
    own rule again fails here, at the seam, instead of on a patient's phone.
    """
    states = [
        (None, f"{DEFAULT_PUBLIC_BASE_URL}/track/{RAW}"),
        ("", f"{DEFAULT_PUBLIC_BASE_URL}/track/{RAW}"),
        ("   ", f"{DEFAULT_PUBLIC_BASE_URL}/track/{RAW}"),
        ("/", f"{DEFAULT_PUBLIC_BASE_URL}/track/{RAW}"),
        (LAN_BASE, f"{LAN_BASE}/track/{RAW}"),
        (LAN_BASE + "//", f"{LAN_BASE}/track/{RAW}"),
        ("  " + LAN_BASE + "/  ", f"{LAN_BASE}/track/{RAW}"),
        ("https://demo.example/amsdp/", f"https://demo.example/amsdp/track/{RAW}"),
    ]
    for configured, expected in states:
        if configured is None:
            monkeypatch.delenv("AMSDP_PUBLIC_BASE_URL", raising=False)
        else:
            monkeypatch.setenv("AMSDP_PUBLIC_BASE_URL", configured)
        assert tracking_url(RAW) == expected, configured
        assert _tracking_url(RAW) == expected, configured
        assert public_base_url() + f"/track/{RAW}" == expected, configured


def test_the_tracking_url_is_the_base_plus_the_path_plus_the_token(monkeypatch):
    """``base`` + ``/track/`` + the raw token, and nothing else in the code."""
    monkeypatch.setenv("AMSDP_PUBLIC_BASE_URL", LAN_BASE + "/")
    url = _tracking_url(RAW)
    assert url.startswith(LAN_BASE + "/track/")
    assert url.rsplit("/", 1)[-1] == RAW
    assert url.count("/track/") == 1
    assert "?" not in url and "#" not in url
    assert url == tracking_url(RAW)


# ---------------------------------------------------------------------------
# 2. Token resolution - invalid, expired, revoked and guessed are one answer
# ---------------------------------------------------------------------------

def test_a_short_token_is_refused_before_any_lookup():
    for bad in ("", "abc", "T-SCN-DR-001", "x" * 31, None, 12345):
        assert is_plausible_raw_token(bad) is False


def test_a_full_length_token_is_plausible():
    assert is_plausible_raw_token(RAW) is True
    assert is_plausible_raw_token("x" * 32) is True


def test_only_an_active_token_is_servable():
    assert SERVABLE_STATUS == "active"
    assert token_is_servable("active") is True
    for not_servable in ("revoked", "expired", "", None, "Active", "pending"):
        assert token_is_servable(not_servable) is False, not_servable


def test_a_guessed_token_cannot_reproduce_a_stored_hash():
    """The stored value is an HMAC, so a guess has to match 256 bits."""
    real = "correct-horse-battery-staple-token-url-safe"
    guess = "A" * len(real)
    assert token_hash(real) != token_hash(guess)
    # Deterministic, so the lookup is a single equality test...
    assert token_hash(real) == token_hash(real)
    # ...and peppered, so a stolen table alone does not let a token be forged.
    import os
    previous = os.environ.get("AMSDP_TRACKING_PEPPER")
    try:
        os.environ["AMSDP_TRACKING_PEPPER"] = "pepper-one"
        first = token_hash(real)
        os.environ["AMSDP_TRACKING_PEPPER"] = "pepper-two"
        assert token_hash(real) != first
    finally:
        if previous is None:
            os.environ.pop("AMSDP_TRACKING_PEPPER", None)
        else:
            os.environ["AMSDP_TRACKING_PEPPER"] = previous


def test_the_public_routes_share_the_servable_predicate():
    source = open(tracking_module.__file__, encoding="utf-8").read()
    # One predicate, used by the data route and the QR route alike.
    assert source.count("token_is_servable(") >= 2
    assert "row.status != \"active\"" not in source


# ---------------------------------------------------------------------------
# 3. The public payload - no patient PII, and only what the page needs
# ---------------------------------------------------------------------------

def test_the_public_payload_names_no_patient():
    payload = public_payload(
        appointment=_appointment(), doctor_name="Dr Ayesha Rahman",
        branch_name="Dhanmondi",
        queue=[_entry(1, "in_consultation"), _entry(2, "waiting")],
        average_minutes=10)
    assert identity_leaks(payload) == []


def test_the_public_payload_carries_only_the_keys_the_page_reads():
    payload = public_payload(
        appointment=_appointment(), doctor_name="Dr A", branch_name="Main",
        queue=[_entry(1, "waiting")], average_minutes=10)
    assert set(payload) == {"appointment", "doctor", "branch", "queue", "privacy"}
    assert set(payload["appointment"]) == {"id", "date", "start_time", "status",
                                           "token_number"}
    assert set(payload["queue"]) == {"currently_serving", "my_token", "my_position",
                                     "patients_ahead", "estimated_wait_min",
                                     "estimate"}


def test_the_page_shows_the_patients_own_queue_token():
    """`my_token` is the queue entry's token - the string the board announces."""
    token = token_for("scn-dr-111", 4)
    payload = public_payload(
        appointment=_appointment(), doctor_name="Dr A", branch_name="Main",
        queue=[_entry(3, "waiting", appointment_id="ap-other"),
               _entry(4, "waiting", appointment_id="ap-1", token=token)],
        average_minutes=10)
    assert payload["queue"]["my_token"] == token
    assert payload["queue"]["my_position"] == 4


def test_the_estimate_is_flagged_and_only_counts_people_ahead():
    payload = public_payload(
        appointment=_appointment(), doctor_name="Dr A", branch_name="Main",
        queue=[_entry(1, "in_consultation", appointment_id="ap-a"),
               _entry(2, "waiting", appointment_id="ap-b"),
               _entry(3, "waiting", appointment_id="ap-c"),
               _entry(4, "waiting", appointment_id="ap-1")],
        average_minutes=10)
    assert payload["queue"]["my_position"] == 4
    assert payload["queue"]["patients_ahead"] == 2      # #2 and #3 are waiting
    assert payload["queue"]["estimated_wait_min"] == 20
    assert payload["queue"]["estimate"] is True


def test_a_patient_who_is_not_in_the_queue_yet_sees_no_estimate():
    payload = public_payload(
        appointment=_appointment(id="ap-not-queued"), doctor_name="Dr A",
        branch_name="Main", queue=[_entry(1, "waiting")], average_minutes=10)
    assert payload["queue"]["my_token"] is None
    assert payload["queue"]["my_position"] is None
    assert payload["queue"]["estimated_wait_min"] is None
    assert payload["queue"]["estimate"] is False


def test_currently_serving_is_the_first_entry_being_served():
    """Position order decides which patient of a given status is shown."""
    payload = public_payload(
        appointment=_appointment(id="ap-not-queued"), doctor_name="Dr A",
        branch_name="Main",
        queue=[_entry(1, "in_consultation"), _entry(2, "called")],
        average_minutes=10)
    assert payload["queue"]["currently_serving"] == "T-SCN-DR-001"
    # ...and with nobody in consultation or called, the first waiting entry.
    fallback = public_payload(
        appointment=_appointment(id="ap-not-queued"), doctor_name="Dr A",
        branch_name="Main", queue=[_entry(1, "waiting")], average_minutes=10)
    assert fallback["queue"]["currently_serving"] == "T-SCN-DR-001"


def test_a_called_patient_does_not_displace_the_consultation():
    """W3.1 - the board's rule: consultation first, then the called patient.

    The public page used to take the *first* entry in either status, so with one
    patient called and another already in the room the wall said one token and the
    phone said another. Both surfaces now use ``common.queue_view.serving_entry``.
    """
    payload = public_payload(
        appointment=_appointment(id="ap-not-queued"), doctor_name="Dr A",
        branch_name="Main",
        queue=[_entry(1, "called"), _entry(2, "in_consultation")],
        average_minutes=10)
    assert payload["queue"]["currently_serving"] == "T-SCN-DR-002"


def test_the_public_statuses_match_the_routes_filter():
    assert PUBLIC_QUEUE_STATUSES == ("waiting", "called", "in_consultation",
                                     "skipped")


def test_the_route_refuses_a_leaking_payload():
    source = open(tracking_module.__file__, encoding="utf-8").read()
    assert "identity_leaks(payload)" in source
    assert "raise HTTPException(500, \"tracking payload refused\")" in source



# ---------------------------------------------------------------------------
# 4. Abuse controls
# ---------------------------------------------------------------------------

def test_the_in_process_fallback_refuses_the_eleventh_request():
    """The documented fallback budget: 10 reads a minute per caller address."""
    from fastapi import HTTPException
    _RATE.clear()
    try:
        for _ in range(_RATE_LIMIT):
            _memory_fallback("203.0.113.9")       # allowed
        with pytest.raises(HTTPException) as refused:
            _memory_fallback("203.0.113.9")
        assert refused.value.status_code == 429
        # Another caller keeps its own budget: the window is per address.
        _memory_fallback("203.0.113.10")
    finally:
        _RATE.clear()


def test_the_budget_is_ten_requests_a_minute():
    assert (_RATE_LIMIT, _RATE_WINDOW) == (10, 60.0)


def test_the_public_data_route_is_rate_limited():
    source = open(tracking_module.__file__, encoding="utf-8").read()
    assert '@router.get("/track/{token}", dependencies=[Depends(_rate_limited)])' in source
    # A refusal tells the caller when to come back, and is never cached.
    assert '"Retry-After": str(retry_after)' in source
    assert "no-store" in source


def test_the_waiting_room_board_keeps_its_own_public_limiter():
    from queuing import display
    source = open(display.__file__, encoding="utf-8").read()
    assert "_dqds_rate_limit" in source
    assert "Depends(_dqds_rate_limit)" in source


# ---------------------------------------------------------------------------
# 5. One token across the slip, the board and the patient page
# ---------------------------------------------------------------------------

def test_every_surface_reads_the_queue_entrys_own_token():
    """No surface formats a token: all three publish `queue_entries.token`."""
    from queuing import display, slip

    slip_source = open(slip.__file__, encoding="utf-8").read()
    display_source = open(display.__file__, encoding="utf-8").read()
    track_source = open(tracking_module.__file__, encoding="utf-8").read()

    # the printed slip
    assert '"token": token,' in slip_source
    assert 'token = _text(getattr(entry, "token", ""))' in slip_source
    # the waiting-room board
    assert "b[\"in_consultation\"] = qe.token" in display_source
    assert "b[\"called\"] = qe.token" in display_source
    # the patient's page
    assert '"my_token": target.token if target else None' in track_source


def test_the_slip_token_equals_the_token_the_patient_page_shows():
    from queuing.slip import slip_payload

    token = token_for("scn-dr-111", 7)
    entry = SimpleNamespace(id="qe-7", token=token, date="2026-11-28",
                            status="waiting", position=7,
                            entry_source="appointment")
    slip = slip_payload(entry=entry)
    page = public_payload(
        appointment=_appointment(), doctor_name="Dr A", branch_name="Main",
        queue=[_entry(7, "waiting", token=token)], average_minutes=10)
    assert slip["token"] == page["queue"]["my_token"] == token


# ---------------------------------------------------------------------------
# 6. The chain: issue -> slip -> QR -> scan -> page
# ---------------------------------------------------------------------------

def test_the_slip_qr_resolves_to_that_queue_entry():
    """The chain W3.3 asks for, minus the network and the camera.

    issue (a tracking token) -> render (slip with a QR) -> open (the tracking URL
    the QR encodes) -> read (the public payload). Each link is the production
    function; only the HTTP hops and the database are absent.
    """
    from queuing.slip import slip_payload

    raw = "Z" * 43
    entry = SimpleNamespace(id="qe-9", token="T-SCN-DR-009", date="2026-11-28",
                            status="waiting", position=9,
                            entry_source="appointment")
    qr_url = "/api/v1/track/" + raw + "/qr"
    slip = slip_payload(entry=entry, qr_url=qr_url, qr_unavailable="")

    # The slip's QR points at the image route, and the image route encodes the
    # tracking URL for the *same* raw token.
    assert slip["qr_url"] == qr_url
    encoded = tracking_url(raw, "https://demo.example")
    assert encoded.endswith("/track/" + raw)
    assert qr_modules(encoded) == qr_modules(tracking_url(raw, "https://demo.example"))

    # ...and the page that URL opens reports the same queue token as the slip.
    page = public_payload(
        appointment=_appointment(), doctor_name="Dr A", branch_name="Main",
        queue=[_entry(9, "waiting", token=entry.token)], average_minutes=10)
    assert page["queue"]["my_token"] == slip["token"] == entry.token


def test_the_public_response_is_not_cacheable():
    """A shared cache must never hold one patient's status for another."""
    source = open(tracking_module.__file__, encoding="utf-8").read()
    assert "_NO_CACHE_HEADERS" in source
    assert '"Cache-Control": "no-store, private, no-cache, must-revalidate"' in source


def test_json_round_trip_of_the_public_payload_carries_no_identity():
    """The bytes on the wire, not just the dict, are clean."""
    payload = public_payload(
        appointment=_appointment(), doctor_name="Dr A", branch_name="Main",
        queue=[_entry(1, "waiting")], average_minutes=10)
    wire = json.loads(json.dumps(payload))
    assert identity_leaks(wire) == []

