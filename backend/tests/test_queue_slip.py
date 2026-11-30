"""MP-12 / W3.2 - the staff token slip: payload, privacy, permission, token identity.

What this module tests
----------------------
:mod:`queuing.slip` is split so the decisions can be exercised without a server:

* :func:`~queuing.slip.slip_payload` builds the printed slip from a queue entry;
* :func:`~queuing.slip.qr_plan` decides whether the slip may carry a QR;
* :func:`~queuing.slip.may_print_slip` applies the capability rule;
* :func:`~queuing.slip.identity_leaks` re-checks a finished payload for identity.

The four properties W3.2 asks for are asserted here rather than described:

1. **Token consistency** - the slip's token is byte-identical to the entry's
   stored token. The slip never formats one, and
   :func:`test_the_slip_never_formats_a_token` pins that.
2. **Privacy** - token-only identity, by construction: the builder is never given
   a ``Patient`` row, and a payload that did carry a name fails
   :func:`identity_leaks`.
3. **Permission** - the print route is gated on an existing capability, and the
   QR on the same capability the standalone issuance route uses. A grant narrowed
   to one branch does not answer for another.
4. **No second allocator** - the module contains no counter and no token
   generation; it reuses ``common.tracking_tokens``.

What it does **not** prove
--------------------------
* The HTTP routes themselves (``GET /api/v1/queue/{id}/slip`` and ``POST
  .../slip/print``) need the database. PostgreSQL is **BLOCKED** on this host, so
  their end-to-end behaviour is IMPLEMENTED, not VERIFIED.
* That a real thermal printer or A4 driver renders the page correctly. That is a
  manual step, documented in the W3.2/W3.3 report and the operator checklist.
* That a phone camera can read the printed QR. Also manual; see the checklist.
"""

from types import SimpleNamespace
from pathlib import Path

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

import common.models                                             # noqa: F401
from common.audit import record_audit
from common.auth import AuthContext
from common.database import Base
from common.models import AuditEvent, TrackingToken
from common.queue_tokens import token_for

from queuing import slip as slip_module
from queuing.slip import (DEFAULT_SLIP_LAYOUT, FORBIDDEN_IDENTITY_KEYS,
                          QR_ALREADY_ISSUED, QR_NO_APPOINTMENT,
                          QR_NOT_AUTHORISED, QR_NOT_REQUESTED, SLIP_AUDIT_ACTION,
                          SLIP_CAPABILITIES, SLIP_LAYOUTS, SLIP_VERSION, SlipError,
                          identity_leaks, may_print_slip, qr_plan, slip_payload)


# ---------------------------------------------------------------------------
# Fixtures - plain objects, no database
# ---------------------------------------------------------------------------

def _entry(**over):
    """A queue entry as the routes see it: the token is already issued."""
    base = dict(id="qe-1", token="T-SCN-DR-001", date="2026-11-28",
                status="waiting", position=3, entry_source="appointment",
                appointment_id="ap-1", organization_id="org-1",
                branch_id="br-1", doctor_id="scn-dr-111")
    base.update(over)
    return SimpleNamespace(**base)


def _appointment(**over):
    """An appointment with the booking-time chamber snapshot (never live data)."""
    base = dict(id="ap-1", token_number="T-SCN-DR-001", start_time="19:30",
                floor_name="2nd Floor", department_name="Cardiology",
                room_name="204")
    base.update(over)
    return SimpleNamespace(**base)


def _auth(role="receptionist", grants=None, doctor_ids=None, branch_id="br-1"):
    return AuthContext(user_id="u-1", organization_id="org-1", branch_id=branch_id,
                       role=role, username=role, locale="bn", status="active",
                       token_payload={}, doctor_id=None,
                       assigned_doctor_ids=doctor_ids,
                       capability_grants=grants or [])


# ---------------------------------------------------------------------------
# 1. Token consistency - one token, one source
# ---------------------------------------------------------------------------

def test_the_slip_prints_the_stored_token_byte_for_byte():
    entry = _entry(token="T-DEMO-D-007")
    payload = slip_payload(entry=entry, doctor_name="Dr A", branch_name="Main",
                           appointment=_appointment(token_number="T-DEMO-D-007"))
    assert payload["token"] == entry.token == "T-DEMO-D-007"
    assert payload["token_source"] == "queue_entry"
    assert payload["token_consistent"] is True
    # The booking token agrees, so it is not repeated on the paper.
    assert payload["booking_token"] == ""


def test_the_slip_prints_whatever_the_allocator_issued():
    for issued in (token_for("scn-dr-111", 1),
                   token_for("scn-dr-111", 12, "CARDIOLOGY"[:8], 4),
                   "T-X-000001"):
        assert slip_payload(entry=_entry(token=issued))["token"] == issued


def test_a_differing_booking_token_is_surfaced_not_resolved():
    """The booking service numbers appointments from its own serial.

    When the two differ the slip prints the *queue* token (the string the patient
    is called by) and reports the booking token, so the difference is visible to
    staff instead of being silently picked apart.
    """
    payload = slip_payload(entry=_entry(token="T-SCN-DR-004"),
                           appointment=_appointment(token_number="T-SCN-DR-002"))
    assert payload["token"] == "T-SCN-DR-004"
    assert payload["booking_token"] == "T-SCN-DR-002"


def test_the_slip_never_formats_a_token():
    """No formatting authority may live here: the allocator's string is final."""
    source = open(slip_module.__file__, encoding="utf-8").read()
    for forbidden in ("token_for(", "allocate_daily_token(", "COUNT(*)", "%03d"):
        assert forbidden not in source, f"slip.py must not contain {forbidden}"


def test_an_entry_without_a_token_cannot_be_printed():
    with pytest.raises(SlipError):
        slip_payload(entry=_entry(token=""))


# ---------------------------------------------------------------------------
# 2. Privacy - token-only identity, by construction
# ---------------------------------------------------------------------------

def test_the_slip_carries_no_patient_identity():
    payload = slip_payload(entry=_entry(), doctor_name="Dr A",
                           branch_name="Main", appointment=_appointment())
    assert payload["identity"] == {"mode": "token_only",
                                   "includes_patient_identity": False,
                                   "fields": []}
    assert identity_leaks(payload) == []


def test_the_builder_is_never_given_a_patient():
    """Privacy is structural: there is no parameter a name could arrive through."""
    import inspect
    params = set(inspect.signature(slip_payload).parameters)
    for forbidden in ("patient", "patient_name", "patient_mobile", "mobile"):
        assert forbidden not in params


def test_identity_detection_actually_detects():
    """The guard must fail on a leaking payload, or it proves nothing."""
    assert identity_leaks({"patient_name": "Rahim"}) == ["patient_name"]
    assert identity_leaks({"a": {"mobile": "01790000000"}}) == ["a.mobile"]
    assert identity_leaks({"rows": [{"patient_id": "p-1"}]}) == ["rows[0].patient_id"]
    # The declaration node itself is exempt, and so is staff/facility naming.
    assert identity_leaks({"identity": {"includes_patient_identity": False}}) == []
    assert identity_leaks({"doctor_name": "Dr A", "branch_name": "Main"}) == []


def test_every_forbidden_key_is_actually_forbidden():
    for key in FORBIDDEN_IDENTITY_KEYS:
        assert identity_leaks({key: "x"}) == [key], key


# ---------------------------------------------------------------------------
# 3. Content - what the paper shows, and where it comes from
# ---------------------------------------------------------------------------

def test_the_slip_shows_doctor_branch_department_room_date_and_time():
    payload = slip_payload(entry=_entry(), doctor_name="Dr Ayesha Rahman",
                           branch_name="Dhanmondi", appointment=_appointment())
    assert payload["doctor_name"] == "Dr Ayesha Rahman"
    assert payload["branch_name"] == "Dhanmondi"
    assert payload["department"] == "Cardiology"
    assert payload["room"] == "204"
    assert payload["floor"] == "2nd Floor"
    assert payload["location_label"] == "2nd Floor / Cardiology / 204"
    assert payload["date"] == "2026-11-28"
    assert payload["start_time"] == "19:30"
    assert payload["token"] == "T-SCN-DR-001"


def test_a_walk_in_slip_prints_the_token_alone():
    """No appointment means no chamber snapshot - and no invented room."""
    payload = slip_payload(entry=_entry(entry_source="walk_in",
                                        appointment_id=None, token="T-SCN-DR-002"),
                           doctor_name="Dr A", branch_name="Main")
    assert payload["room"] == "" and payload["floor"] == ""
    assert payload["department"] == ""
    assert payload["location_label"] == ""
    assert payload["start_time"] == ""
    assert payload["token"] == "T-SCN-DR-002"


def test_an_unsupported_layout_is_refused():
    for bad in ("", "roll", "A4"):
        with pytest.raises(SlipError):
            slip_payload(entry=_entry(), layout=bad)


def test_both_layouts_are_thermal_and_a4():
    assert SLIP_LAYOUTS == ("thermal", "a4")
    assert DEFAULT_SLIP_LAYOUT == "thermal"
    for layout in SLIP_LAYOUTS:
        assert slip_payload(entry=_entry(), layout=layout)["layout"] == layout


def test_print_count_and_reprint_indicator():
    first = slip_payload(entry=_entry(), print_count=1)
    again = slip_payload(entry=_entry(), print_count=2)
    assert (first["print_count"], first["reprint"]) == (1, False)
    assert (again["print_count"], again["reprint"]) == (2, True)


def test_the_payload_declares_its_own_audit_action():
    payload = slip_payload(entry=_entry())
    assert payload["slip_version"] == SLIP_VERSION
    assert payload["audit_action"] == SLIP_AUDIT_ACTION == "queue.slip_printed"



# ---------------------------------------------------------------------------
# 4. Permission
# ---------------------------------------------------------------------------

def test_the_front_desk_a_doctor_and_an_assistant_may_print():
    for role in ("receptionist", "doctor", "assistant", "branch_admin", "org_admin"):
        assert may_print_slip(_auth(role), "br-1") is True, role


def test_a_role_with_no_queue_work_cannot_print():
    assert may_print_slip(_auth("unassigned"), "br-1") is False


def test_a_branch_narrowed_grant_does_not_answer_for_another_branch():
    grants = [{"capability": "queue.checkin", "branch_id": "br-B"}]
    auth = _auth("unassigned", grants=grants)
    assert may_print_slip(auth, "br-B") is True
    assert may_print_slip(auth, "br-C") is False


def test_every_slip_capability_already_exists_in_the_role_matrix():
    """No new privilege: each capability in the list is granted to some role."""
    from common.permissions import PERMISSIONS
    granted = {cap for caps in PERMISSIONS.values() for cap in caps}
    for capability in SLIP_CAPABILITIES:
        assert capability in granted, f"{capability} is not an existing capability"


# ---------------------------------------------------------------------------
# 5. The QR decision - named refusals, never a silent blank
# ---------------------------------------------------------------------------

def test_a_qr_is_issued_when_everything_lines_up():
    assert qr_plan(requested=True, has_appointment=True, may_issue=True,
                   existing_status="") == {"issue": True, "qr_unavailable": ""}
    # A revoked token may be replaced, exactly as the standalone route allows.
    assert qr_plan(requested=True, has_appointment=True, may_issue=True,
                   existing_status="revoked")["issue"] is True
    assert qr_plan(requested=True, has_appointment=True, may_issue=True,
                   existing_status="expired")["issue"] is True


def test_every_refusal_is_named():
    assert qr_plan(requested=False, has_appointment=True, may_issue=True) == \
        {"issue": False, "qr_unavailable": QR_NOT_REQUESTED}
    assert qr_plan(requested=True, has_appointment=False, may_issue=True) == \
        {"issue": False, "qr_unavailable": QR_NO_APPOINTMENT}
    assert qr_plan(requested=True, has_appointment=True, may_issue=False) == \
        {"issue": False, "qr_unavailable": QR_NOT_AUTHORISED}
    assert qr_plan(requested=True, has_appointment=True, may_issue=True,
                   existing_status="active") == \
        {"issue": False, "qr_unavailable": QR_ALREADY_ISSUED}


def test_an_already_issued_token_is_never_replaced():
    """A card already in a patient's pocket must keep working."""
    plan = qr_plan(requested=True, has_appointment=True, may_issue=True,
                   existing_status="active")
    assert plan["issue"] is False
    assert plan["qr_unavailable"] == "already_issued"


# ---------------------------------------------------------------------------
# 6. The QR target - the existing patient page, and nothing else
# ---------------------------------------------------------------------------

def test_the_qr_image_is_the_existing_tracking_endpoint():
    """The slip does not add a QR renderer; it points at the PQT route's image."""
    source = open(slip_module.__file__, encoding="utf-8").read()
    assert '"/api/v1/track/" + raw_token + "/qr"' in source


def test_the_standalone_route_delegates_to_the_one_url_builder():
    from common import tracking_tokens
    raw, _, _ = tracking_tokens.generate_raw_token()
    assert tracking_tokens.tracking_url(raw, "https://demo.example") == \
        f"https://demo.example/track/{raw}"
    tracking_source = (Path(slip_module.__file__).resolve().parent.parent
                       / "appointment" / "tracking.py").read_text(encoding="utf-8")
    assert "return tracking_url(raw_token)" in tracking_source
    # ...and one length rule, so a short probe never reaches a hash lookup.
    assert "is_plausible_raw_token(token)" in tracking_source



# ---------------------------------------------------------------------------
# 7. Wiring - the routes exist where the rest of the queue service lives
# ---------------------------------------------------------------------------

def test_the_routes_are_mounted_on_the_queue_service():
    from queuing.main import app
    paths = set(app.openapi()["paths"])
    assert "/api/v1/queue/{entry_id}/slip" in paths
    assert "/api/v1/queue/{entry_id}/slip/print" in paths


def test_scope_is_shared_with_the_queue_list_not_reimplemented():
    source = open(slip_module.__file__, encoding="utf-8").read()
    assert "_scoped_entry_or_404" in source      # reused from queuing.main
    assert "organization_id == auth.organization_id" not in source, \
        "slip.py must not carry its own organisation predicate"


def test_the_preview_is_a_read_and_the_print_is_audited():
    source = open(slip_module.__file__, encoding="utf-8").read()
    preview = source.split("def read_slip", 1)[1].split("def print_slip", 1)[0]
    assert "record_audit" not in preview
    assert 'require_permission("queue.view")' in source
    printing = source.split("def print_slip", 1)[1]
    assert "record_audit" in printing
    assert "action=SLIP_AUDIT_ACTION" in printing
    assert SLIP_AUDIT_ACTION == "queue.slip_printed"
    assert '"reprint": payload["reprint"]' in printing


def test_the_print_audit_records_no_patient_data():
    source = open(slip_module.__file__, encoding="utf-8").read()
    printing = source.split("def print_slip", 1)[1]
    for forbidden in ("patient_name", "patient_id", "mobile", "phone"):
        assert forbidden not in printing, f"print audit must not record {forbidden}"


def test_token_issuance_is_shared_with_the_standalone_route():
    """One implementation of issuance - not two that can drift."""
    source = open(slip_module.__file__, encoding="utf-8").read()
    assert "issue_tracking_token_row" in source
    # The QR issuance writes the existing audit action, so the trail stays one list.
    assert "pqt.token_issued" in source


# ---------------------------------------------------------------------------
# 8. The reprint indicator comes from the append-only audit trail (scratch DB)
# ---------------------------------------------------------------------------

def _create_sqlite_schema(engine):
    restored = []
    for table in Base.metadata.tables.values():
        for index in table.indexes:
            options = getattr(index, "dialect_kwargs", {}) or {}
            if index.unique and any(key.startswith("postgresql") for key in options):
                restored.append((index, index.unique))
                index.unique = False
    try:
        Base.metadata.create_all(engine)
    finally:
        for index, unique in restored:
            index.unique = unique


@pytest.fixture()
def session():
    engine = create_engine("sqlite://")
    _create_sqlite_schema(engine)
    s = Session(engine)
    try:
        yield s
    finally:
        s.rollback()
        s.close()


def _record_print(session, entry):
    record_audit(session, service="queuing", org_id=entry.organization_id,
                 branch_id=entry.branch_id, action=SLIP_AUDIT_ACTION,
                 target_type="queue_entry", target_id=entry.id, actor_id="u-1",
                 actor_role="receptionist",
                 after={"token": entry.token, "layout": "thermal", "print_count": 1,
                        "reprint": False, "qr": "none:not_requested"},
                 reason="staff token slip printed")


def test_prior_prints_counts_only_this_entry(session):
    entry = _entry()
    other = _entry(id="qe-2")
    assert slip_module._prior_prints(session, entry) == 0
    _record_print(session, entry)
    session.flush()
    assert slip_module._prior_prints(session, entry) == 1
    _record_print(session, other)
    session.flush()
    assert slip_module._prior_prints(session, entry) == 1
    _record_print(session, entry)
    session.flush()
    assert slip_module._prior_prints(session, entry) == 2


def test_prior_prints_ignores_other_audit_actions(session):
    entry = _entry()
    record_audit(session, service="queuing", org_id=entry.organization_id,
                 branch_id=entry.branch_id, action="queue.checkin",
                 target_type="queue_entry", target_id=entry.id, actor_id="u-1",
                 actor_role="receptionist", after={"status": "waiting"})
    session.flush()
    assert slip_module._prior_prints(session, entry) == 0


def test_the_second_print_is_a_reprint(session):
    """The flag the audit records and the flag the paper shows are the same one."""
    entry = _entry()
    _record_print(session, entry)
    session.flush()
    payload = slip_payload(entry=entry,
                           print_count=slip_module._prior_prints(session, entry) + 1)
    assert (payload["print_count"], payload["reprint"]) == (2, True)


def test_the_audit_row_carries_no_patient_data(session):
    entry = _entry()
    _record_print(session, entry)
    session.flush()
    row = session.query(AuditEvent).filter(
        AuditEvent.action == SLIP_AUDIT_ACTION).one()
    assert row.target_id == entry.id
    assert row.actor_id == "u-1"
    assert identity_leaks(row.after) == []
    assert row.after["token"] == "T-SCN-DR-001"



# ---------------------------------------------------------------------------
# 9. Tracking-token helpers the slip relies on (shared with the PQT routes)
# ---------------------------------------------------------------------------

def test_existing_token_status_reports_the_stored_status(session):
    """One row per appointment, so the status is unambiguous.

    ``tracking_tokens.appointment_id`` is UNIQUE: a stale second row cannot exist
    to shadow the live one, which is why "active" needs no tie-break.
    """
    assert slip_module.existing_token_status(session, "ap-1") == ""
    session.add(TrackingToken(id="t-1", appointment_id="ap-1", token_hash="h1",
                              token_prefix="abcd1234", status="revoked"))
    session.flush()
    assert slip_module.existing_token_status(session, "ap-1") == "revoked"
    assert slip_module.existing_token_status(session, "ap-none") == ""


def test_issuance_replaces_a_revoked_row_and_returns_the_raw_token(session):
    session.add(TrackingToken(id="t-1", appointment_id="ap-1", token_hash="h1",
                              token_prefix="abcd1234", status="revoked"))
    session.flush()
    raw = slip_module.issue_tracking_token_row(session, "ap-1")
    session.flush()
    rows = session.query(TrackingToken).filter(
        TrackingToken.appointment_id == "ap-1").all()
    assert len(rows) == 1 and rows[0].status == "active"
    assert len(raw) >= 32 and rows[0].token_hash != raw   # only the hash is stored

# ---------------------------------------------------------------------------
# 10. The module imports in the container's launch mode (regression, A-6b)
# ---------------------------------------------------------------------------

def test_the_queue_scope_helper_imports_when_slip_is_a_top_level_module():
    """The image runs ``uvicorn main:app``, so in the container ``slip`` is a
    *top-level* module and ``.main`` has no package sibling to resolve against.

    A bare ``from .main import _scoped_entry_or_404`` therefore raised
    ``ImportError`` inside the request: every slip route answered **500** while
    every test in this file passed, because they import ``queuing.slip``, where
    the relative form works. The guarded fallback is what makes the two launch
    modes agree - exactly the shape ``queuing/recovery.py`` already uses.
    """
    with open(slip_module.__file__, encoding="utf-8") as handle:
        source = handle.read()

    assert "from main import _scoped_entry_or_404" in source, (
        "slip must fall back to the top-level import for the container's "
        "``uvicorn main:app`` launch mode")
    index = source.index("from .main import _scoped_entry_or_404")
    assert "try:" in source[max(0, index - 160):index], (
        "the relative import must be guarded by try/except, not unconditional")

