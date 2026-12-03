"""MP-12 / W3.2 - the staff-side token slip.

The slip is *derived*, never allocated. Three rules shape this module, and each
one is enforced here rather than described in a report:

1. **One token, one source.** The slip prints ``queue_entries.token`` exactly as
   it was stored by :func:`common.queue_tokens.allocate_daily_token`. Nothing in
   this module formats, recomputes, pads or reformats a token, so the slip, the
   queue list, the waiting-room display and the patient's tracking page cannot
   disagree about what the token reads. ``token`` in the payload is a copy of the
   stored string, and the response carries ``token_consistent: true`` to say so.

2. **Token-only identity.** :func:`slip_payload` is never given a ``Patient``
   row. There is therefore no field it *could* leak: the payload's ``identity``
   node reports ``mode: "token_only"`` and an empty field list, and
   :func:`identity_leaks` re-checks the finished payload before it leaves the
   route. A future edit that adds a name has to add it to the forbidden-key list
   and will fail the test that calls this function.

3. **No second allocator, no server PDF.** The QR is issued through
   ``common.tracking_tokens`` (the same code ``POST /appointments/{id}/tracking-token``
   uses); the paper is produced by the browser's own print dialog, because the
   existing architecture already prints that way for the patient token card.

What the slip does *not* do: it does not issue a token for a walk-in entry that
has no appointment (there is nothing for a tracking token to point at - the model
links ``tracking_tokens`` to ``appointments``), and it does not replace an
already-active tracking token, because a patient may be carrying a card that
would stop working. Both refusals are named in ``qr_unavailable`` instead of
being silently rendered as "no QR".

Print audit: ``queue.slip_printed`` is written per print with the actor, the
queue entry, the token, the layout and whether it was a reprint. No patient data
is recorded, and the reprint flag is *derived* from the append-only audit trail
rather than stored on a mutable row (so it cannot be reset by an edit).
"""

from datetime import datetime, timezone

import sqlalchemy as sa
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from common.audit import record_audit
from common.auth import AuthContext, get_current_user, require_permission
from common.database import SessionFactory
from common.locations import NO_ROOM, room_payload
from common.models import Appointment, AuditEvent, Branch, Doctor
from common.pii import PATIENT_IDENTITY_KEYS
from common.pii import identity_leaks as _shared_identity_leaks
from common.tracking_tokens import (existing_token_status,
                                   issue_tracking_token_row, token_prefix_of)

router = APIRouter(prefix="/api/v1/queue", tags=["queue-slip"])


#: Payload contract version. Bumped when a printer/consumer must change.
SLIP_VERSION = "1.0"

#: The append-only audit action one printed slip writes.
SLIP_AUDIT_ACTION = "queue.slip_printed"

#: Supported paper layouts. ``thermal`` is an 80 mm receipt roll (58 mm still
#: prints - the sheet is 74 mm wide and the browser scales the page); ``a4`` is
#: a normal sheet. The page sets ``@page`` per layout, so this list is the single
#: authority for what a client may ask for.
SLIP_LAYOUTS = ("thermal", "a4")
DEFAULT_SLIP_LAYOUT = "thermal"

#: The only identity mode this platform currently approves for a printed slip.
IDENTITY_TOKEN_ONLY = "token_only"

#: Capabilities any one of which allows a slip to be printed. These are existing
#: capabilities - no new privilege is introduced: printing a slip is part of
#: checking a patient in, calling the queue or consulting.
SLIP_CAPABILITIES = ("queue.manage", "queue.checkin", "queue.consult",
                     "appointment.check_in")

#: Capability required to mint a *new* tracking token from the slip. It is the
#: same capability the standalone issuance route demands, deliberately: "who may
#: issue a patient tracking link" must have exactly one answer.
QR_ISSUE_CAPABILITY = "appointment.modify"

#: Why a slip carries no QR. Named rather than blank, so an operator is told what
#: happened instead of guessing at a missing image.
QR_NOT_REQUESTED = "not_requested"
QR_NO_APPOINTMENT = "no_appointment"
QR_NOT_AUTHORISED = "not_authorised"
QR_ALREADY_ISSUED = "already_issued"

#: Keys that would print patient identity. Kept as a module alias because the slip
#: is the surface this list was written for; the scan itself is shared with the
#: public tracking payload (`common/pii.py`), so the two cannot drift apart.
FORBIDDEN_IDENTITY_KEYS = PATIENT_IDENTITY_KEYS


class SlipError(ValueError):
    """A slip cannot be produced from the state it was given."""


# ---------------------------------------------------------------------------
# Pure decisions - no session, no request, directly testable
# ---------------------------------------------------------------------------

def qr_plan(*, requested: bool, has_appointment: bool, may_issue: bool,
            existing_status: str = "") -> dict:
    """Decide whether this print may carry a QR, and name the reason when not.

    The order of the checks is the order of the reasons an operator can act on:
    "you did not ask for one", "this entry has no appointment", "your role may not
    issue a tracking link", "one is already out with the patient".
    """
    if not requested:
        return {"issue": False, "qr_unavailable": QR_NOT_REQUESTED}
    if not has_appointment:
        return {"issue": False, "qr_unavailable": QR_NO_APPOINTMENT}
    if not may_issue:
        return {"issue": False, "qr_unavailable": QR_NOT_AUTHORISED}
    if existing_status == "active":
        return {"issue": False, "qr_unavailable": QR_ALREADY_ISSUED}
    return {"issue": True, "qr_unavailable": ""}


def may_print_slip(auth: AuthContext, branch_id: str = None) -> bool:
    """Does *auth* hold any capability that allows printing a slip?

    ``branch_id`` narrows a capability granted for one branch only; a grant that
    names another branch answers no, which is what
    :meth:`common.auth.AuthContext.has_capability` already implements.
    """
    return any(auth.has_capability(cap, branch_id) for cap in SLIP_CAPABILITIES)


def may_open_slip(auth: AuthContext, entry) -> bool:
    """May this caller open *entry*'s slip at all?

    DR-SCOPE-02 — the live finding.  A slip link was offered for a queue entry
    belonging to another doctor; the slip route refused it (correctly) with the
    non-disclosing 404 the page renders as "that queue entry was not found, or you
    may not view it".  The backend was right; the *payload* was incomplete, because
    it never told the browser which entries this caller could print.

    One rule, three consumers: the queue payload publishes this answer as
    ``slip_available``, and the queue page renders the slip action only where it is
    true.  Both halves of the answer are asked here —

    * the doctor scope (``may_read_doctor``), the same check ``_entry_or_404``
      applies to a request for one entry; and
    * the print capability (``may_print_slip``), the same check ``_authorise_slip``
      applies to the print route.

    so the button and the route can never disagree.  The route stays the authority:
    this only decides what is *offered*, never what is permitted.
    """
    return (auth.may_read_doctor(entry.doctor_id)
            and may_print_slip(auth, entry.branch_id))

def identity_leaks(payload, _path: str = "", _inside_identity: bool = False) -> list:
    """Key paths in *payload* that would print patient identity.

    Thin wrapper over :func:`common.pii.identity_leaks` so the slip and the public
    tracking page are checked by one scanner; the ``identity`` node itself is
    exempt because it is the declaration that there is no identity.
    """
    return _shared_identity_leaks(payload, forbid=FORBIDDEN_IDENTITY_KEYS)

def _text(value) -> str:
    return "" if value is None else str(value)


def slip_payload(*, entry, doctor_name: str = "", branch_name: str = "",
                 appointment=None, qr_url: str = "",
                 qr_unavailable: str = QR_NOT_REQUESTED, print_count: int = 1,
                 layout: str = DEFAULT_SLIP_LAYOUT, generated_at=None) -> dict:
    """Build the printed slip.

    ``entry`` is a queue entry (anything carrying ``token``, ``date``, ``status``,
    ``position``, ``entry_source`` and ``id``); ``appointment`` is the booking
    whose *snapshot* names the floor, department and room. A walk-in entry has no
    appointment, so those three read empty and the slip prints the token alone -
    never the doctor's current chamber.

    ``print_count`` is the ordinal of *this* print (1 for the first), which is
    what makes ``reprint`` meaningful.
    """
    if layout not in SLIP_LAYOUTS:
        raise SlipError(f"unsupported slip layout: {layout}")

    token = _text(getattr(entry, "token", ""))
    if not token:
        raise SlipError("queue entry has no token: a slip cannot be printed")

    location = room_payload(appointment) if appointment is not None else dict(NO_ROOM)
    booking_token = _text(getattr(appointment, "token_number", "")) \
        if appointment is not None else ""
    count = int(print_count) if print_count else 1

    payload = {
        "slip_version": SLIP_VERSION,
        "entry_id": _text(getattr(entry, "id", "")),
        # The canonical string, copied - not recomputed. See rule 1 in the module
        # docstring; `test_queue_slip.py` asserts byte equality with the entry.
        "token": token,
        "token_source": "queue_entry",
        "token_consistent": True,
        # The booking service numbers appointments from its own serial, so this
        # can legitimately differ from the queue token. It is surfaced (and only
        # when it differs) so a difference is visible instead of silently resolved.
        "booking_token": "" if booking_token == token else booking_token,
        "date": _text(getattr(entry, "date", "")),
        "start_time": _text(getattr(appointment, "start_time", ""))
        if appointment is not None else "",
        "status": _text(getattr(entry, "status", "")),
        "position": getattr(entry, "position", None),
        "entry_source": _text(getattr(entry, "entry_source", "")),
        "doctor_name": _text(doctor_name),
        "branch_name": _text(branch_name),
        "floor": _text(getattr(appointment, "floor_name", ""))
        if appointment is not None else "",
        "department": _text(getattr(appointment, "department_name", ""))
        if appointment is not None else "",
        "room": _text(getattr(appointment, "room_name", ""))
        if appointment is not None else "",
        "location_label": _text(location.get("label", "")),
        "identity": {"mode": IDENTITY_TOKEN_ONLY,
                     "includes_patient_identity": False,
                     "fields": []},
        "qr_url": _text(qr_url),
        "qr_unavailable": _text(qr_unavailable),
        "print_count": count,
        "reprint": count > 1,
        "layout": layout,
        "generated_at": (generated_at or datetime.now(timezone.utc)).isoformat(),
        "audit_action": SLIP_AUDIT_ACTION,
    }
    leaks = identity_leaks(payload)
    if leaks:                       # pragma: no cover - a programming error
        raise SlipError("slip would print patient identity: " + ", ".join(leaks))
    return payload

    return found



# ---------------------------------------------------------------------------
# Route helpers
# ---------------------------------------------------------------------------

def _entry_or_404(session, auth: AuthContext, entry_id: str):
    """The one queue-entry scope rule, plus this route family's doctor rule.

    Organisation and branch scope come from ``queuing.main``'s helper - reused
    rather than re-implemented, so a slip can never be printed for an entry the
    queue list itself would not show. A doctor or assistant is further limited to
    their assigned doctor(s), failing closed with the same non-disclosing 404.
    """
    try:
        from .main import _scoped_entry_or_404  # local: main imports this module
    except ImportError:  # service launched as ``main:app`` in its container
        from main import _scoped_entry_or_404
    entry = _scoped_entry_or_404(session, auth, entry_id)
    if auth.role in ("doctor", "assistant") and not auth.can_access_doctor(entry.doctor_id):
        raise HTTPException(404, "queue entry not found")
    return entry


def _authorise_slip(auth: AuthContext, entry) -> None:
    """403 unless a slip-printing capability is held for the entry's branch.

    A 403 rather than a 404 on purpose: the caller can already *see* the entry
    (the branch scope check above passed), so the only fact being withheld is the
    capability, and saying so is what lets an operator ask for the right grant.
    """
    if not may_print_slip(auth, entry.branch_id):
        raise HTTPException(403, "insufficient permissions")


def _prior_prints(session, entry) -> int:
    """How many slips have already been printed for this entry.

    Read from the append-only audit trail, so the reprint indicator cannot be
    cleared by editing a row - there is no row to edit.
    """
    return int(session.query(sa.func.count(AuditEvent.id)).filter(
        AuditEvent.organization_id == entry.organization_id,
        AuditEvent.action == SLIP_AUDIT_ACTION,
        AuditEvent.target_id == entry.id,
    ).scalar() or 0)


def _assemble(session, auth: AuthContext, entry, *, layout: str, issue_qr: bool):
    """Load the slip's references, decide the QR, and return the payload.

    Shared by the preview (GET) and the print (POST) routes so the two can never
    disagree about what the paper says. When ``issue_qr`` is honoured the caller
    must commit: the token row is added to *this* session, in the same
    transaction as the print audit.
    """
    appointment = None
    if entry.appointment_id:
        appointment = session.query(Appointment).filter(
            Appointment.id == entry.appointment_id,
            Appointment.organization_id == entry.organization_id).first()

    doctor = session.query(Doctor).filter(
        Doctor.id == entry.doctor_id,
        Doctor.organization_id == entry.organization_id).first()
    branch = session.query(Branch).filter(
        Branch.id == entry.branch_id,
        Branch.organization_id == entry.organization_id).first()

    plan = qr_plan(
        requested=bool(issue_qr),
        has_appointment=appointment is not None,
        may_issue=auth.has_capability(QR_ISSUE_CAPABILITY, entry.branch_id),
        existing_status=existing_token_status(session, appointment.id)
        if appointment is not None else "",
    )

    qr_url = ""
    if plan["issue"]:
        raw_token = issue_tracking_token_row(session, appointment.id)
        # Relative on purpose: the browser reaches the appointment service through
        # the Next.js proxy, so the slip works under any configured public host.
        qr_url = "/api/v1/track/" + raw_token + "/qr"
        record_audit(session, service="queuing", org_id=entry.organization_id,
                     branch_id=entry.branch_id, action="pqt.token_issued",
                     target_type="appointment", target_id=appointment.id,
                     actor_id=auth.user_id, actor_role=auth.role,
                     after={"token_prefix": token_prefix_of(raw_token),
                            "issued_from": "queue.slip"},
                     reason="tracking token issued on the staff token slip")

    return slip_payload(
        entry=entry,
        doctor_name=doctor.name if doctor else "",
        branch_name=branch.name if branch else "",
        appointment=appointment,
        qr_url=qr_url,
        qr_unavailable=plan["qr_unavailable"],
        print_count=_prior_prints(session, entry) + 1,
        layout=layout,
    )


class SlipPrintRequest(BaseModel):
    #: ``thermal`` (80 mm receipt, the default) or ``a4``.
    layout: str = DEFAULT_SLIP_LAYOUT
    #: Ask for a QR that resolves to the patient's tracking page. Honoured only
    #: when the entry has an appointment, the caller may issue, and no active
    #: token already exists - see :func:`qr_plan`.
    issue_qr: bool = False


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@router.get("/{entry_id}/slip")
def read_slip(entry_id: str, layout: str = DEFAULT_SLIP_LAYOUT,
              auth: AuthContext = Depends(require_permission("queue.view"))):
    """Preview the slip. Read-only: no token is issued and nothing is audited.

    Any role that may see the queue may preview the slip for an entry it may
    see; printing it is the audited action and is gated separately.
    """
    if layout not in SLIP_LAYOUTS:
        raise HTTPException(422, f"unsupported slip layout: {layout}")
    session = SessionFactory()
    try:
        entry = _entry_or_404(session, auth, entry_id)
        return _assemble(session, auth, entry, layout=layout, issue_qr=False)
    finally:
        session.rollback()
        session.close()


@router.post("/{entry_id}/slip/print")
def print_slip(entry_id: str, data: SlipPrintRequest = None,
               auth: AuthContext = Depends(get_current_user)):
    """Record one printed slip and answer what the paper says.

    The route does not render anything: the browser prints the page it already
    has. What the route guarantees is that the payload matches the stored queue
    entry, that a QR (when issued) points at that entry's own tracking record, and
    that the print is in the audit trail before the response is returned.
    """
    data = data or SlipPrintRequest()
    if data.layout not in SLIP_LAYOUTS:
        raise HTTPException(422, f"unsupported slip layout: {data.layout}")
    session = SessionFactory()
    try:
        entry = _entry_or_404(session, auth, entry_id)
        _authorise_slip(auth, entry)
        payload = _assemble(session, auth, entry, layout=data.layout,
                            issue_qr=data.issue_qr)
        record_audit(session, service="queuing", org_id=entry.organization_id,
                     branch_id=entry.branch_id, action=SLIP_AUDIT_ACTION,
                     target_type="queue_entry", target_id=entry.id,
                     actor_id=auth.user_id, actor_role=auth.role,
                     # Actor, entry, token, layout, reprint - and nothing that
                     # names the patient.
                     after={"token": payload["token"],
                            "layout": payload["layout"],
                            "print_count": payload["print_count"],
                            "reprint": payload["reprint"],
                            "qr": "issued" if payload["qr_url"]
                            else "none:" + (payload["qr_unavailable"] or "not_requested")},
                     reason="staff token slip printed")
        session.commit()
        return payload
    except HTTPException:
        session.rollback()
        raise
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()
