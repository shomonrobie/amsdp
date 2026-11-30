"""AMSDP Personal Queue Tracking (PQT) — M9-B.

Appointment-service endpoints: token issuance, revocation, tracking data, QR.
"""
import json, os, time

from fastapi import APIRouter, HTTPException, Request, Depends
from pydantic import BaseModel

from common.database import SessionFactory
from common.models import TrackingToken, Appointment, Doctor, Branch, QueueEntry
from common.auth import AuthContext, require_permission
from common.audit import record_audit
from common.pii import identity_leaks
from common.queue_view import ACTIVE_QUEUE_STATUSES, serving_entry
from common.tracking_tokens import (token_hash, revoke_for_appointment,
                                   tracking_url, is_plausible_raw_token,
                                   existing_token_status,
                                   issue_tracking_token_row)
from common.rate_limit import hit

router = APIRouter(prefix="/api/v1", tags=["pqt"])

# ---------------------------------------------------------------------------
# Rate limiting (MP-25 / GAP-20)
#
# The budget now lives in the database, so it is shared by every worker and
# survives a restart.  The in-process window is kept as a *fallback* only: if the
# database cannot be reached, the public page must still answer, and a counter
# that is merely approximate is better than a 500 on a patient's tracking link.
# The fallback is documented here rather than discovered: while it is in force the
# budget is per process again, which is exactly the state MP-25 exists to end.
# ---------------------------------------------------------------------------
_RATE: dict[str, list[float]] = {}
_RATE_LIMIT = 10          # requests
_RATE_WINDOW = 60.0       # seconds
_RATE_HEADERS = ("X-RateLimit-Limit", "X-RateLimit-Remaining", "X-RateLimit-Reset")


def _memory_fallback(ip: str) -> None:
    """Count one request in this process only; raise 429 when over budget."""
    now = time.monotonic()
    ts = [t for t in _RATE.get(ip, []) if now - t < _RATE_WINDOW]
    if len(ts) >= _RATE_LIMIT:
        raise HTTPException(429, "too many requests")
    ts.append(now)
    _RATE[ip] = ts


def _rate_limited(request: Request):
    """Charge one request to the caller's durable budget.

    A refusal carries ``Retry-After`` and the rate headers, so a client can wait
    instead of retrying blindly.  ``304`` and ``429`` are never cached (the route
    already sends ``no-store``).
    """
    ip = request.client.host if request.client else "unknown"
    session = SessionFactory()
    try:
        allowed, remaining, reset_epoch = hit(
            session, f"pqt:{ip}", limit=_RATE_LIMIT,
            window_seconds=int(_RATE_WINDOW))
        session.commit()
    except Exception:
        # Database unavailable: keep the page up with the per-process window.
        session.rollback()
        _memory_fallback(ip)
        return None
    finally:
        session.close()

    if not allowed:
        retry_after = max(1, reset_epoch - int(time.time()))
        raise HTTPException(429, "too many requests", headers={
            "Retry-After": str(retry_after),
            "X-RateLimit-Limit": str(_RATE_LIMIT),
            "X-RateLimit-Remaining": "0",
            "X-RateLimit-Reset": str(reset_epoch),
            **_NO_CACHE_HEADERS,
        })
    return None


_NO_CACHE_HEADERS = {
    "Cache-Control": "no-store, private, no-cache, must-revalidate",
    "Pragma": "no-cache",
}


class TrackingCreateResponse(BaseModel):
    tracking_url: str
    token_prefix: str
    created: bool


# ---------------------------------------------------------------------------
# The public payload - built by a pure function so it can be inspected
# ---------------------------------------------------------------------------
#: The only token status a public link answers for. A revoked or expired token is
#: refused with the *same* 404 as an unknown one: the page must not confirm that a
#: token once existed.
SERVABLE_STATUS = "active"

#: Queue statuses that participate in "who is being seen / how many are ahead".
#: Shared with the waiting-room board so the two cannot publish different sets.
PUBLIC_QUEUE_STATUSES = ACTIVE_QUEUE_STATUSES


def token_is_servable(status) -> bool:
    """Is a tracking-token row's status public?

    W3.3 asks that invalid, expired, revoked and guessed tokens be
    indistinguishable from the patient's side, and this one predicate is what
    answers it for every public route.
    """
    return status == SERVABLE_STATUS


def public_payload(*, appointment, doctor_name: str, branch_name: str,
                   queue, average_minutes: int) -> dict:
    """The public tracking page's data, assembled without touching a session.

    ``queue`` is the day's active entries for that doctor and branch, ordered by
    position. Everything the page shows is derived from those rows:

    * ``currently_serving`` is whoever is in consultation, else the lowest-position
      patient who has been called;
    * ``my_token`` is that appointment's own queue-entry token;
    * ``patients_ahead`` counts only entries ahead of it that are still waiting or
      called;
    * the estimate is ``patients_ahead * average_minutes`` and carries an explicit
      ``estimate`` flag so no consumer can present it as a promise (R-13).

    No patient field is reachable from here: the function is given the appointment,
    two names and queue rows, never a ``Patient``.
    """
    target = next((e for e in queue if e.appointment_id == appointment.id), None)
    # W3.1: the board and this page answer "currently serving" from one rule
    # (`common.queue_view`), so the token on the wall and the token on the phone
    # are the same one.
    serving = serving_entry(queue)

    patients_ahead = 0
    if target is not None:
        patients_ahead = sum(
            1 for e in queue
            if e.position < target.position and e.status in ("waiting", "called"))

    estimated_wait_min = patients_ahead * average_minutes if target else None

    return {
        "appointment": {
            "id": appointment.id,
            "date": str(appointment.appointment_date),
            "start_time": appointment.start_time or "",
            "status": appointment.status,
            "token_number": appointment.token_number or "",
        },
        "doctor": {"name": doctor_name},
        "branch": {"name": branch_name},
        "queue": {
            "currently_serving": serving.token if serving else None,
            "my_token": target.token if target else None,
            "my_position": target.position if target else None,
            "patients_ahead": patients_ahead,
            "estimated_wait_min": estimated_wait_min,
            # MP-25 / R-13: the flag makes the estimate machine-readable as well
            # as labelled in the page, so no consumer can present the number as a
            # promise.
            "estimate": estimated_wait_min is not None,
        },
        "privacy": "This page shows only your appointment.",
    }


# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------

def _tracking_url(raw_token: str) -> str:
    """Delegates to the one builder in ``common.tracking_tokens``.

    W3.2: the staff token slip draws the same QR, so the URL that a printed card
    encodes and the URL the PQT page is served from are now built by one function.
    """
    return tracking_url(raw_token)


@router.post("/appointments/{appointment_id}/tracking-token", status_code=201)
def issue_tracking_token(
    appointment_id: str,
    auth: AuthContext = Depends(require_permission("appointment.modify")),
):
    """Generate and issue a tracking token for an appointment (staff action).

    The raw token is returned exactly once. If an active token already exists
    we cannot re-expose it, so we return 409. A revoked/expired token can be
    replaced with a fresh one.
    """
    session = SessionFactory()
    try:
        appt = session.query(Appointment).filter(
            Appointment.id == appointment_id,
            Appointment.organization_id == auth.organization_id,
        ).first()
        if not appt:
            raise HTTPException(404, "appointment not found")

        existing = existing_token_status(session, appointment_id)
        if existing == "active":
            raise HTTPException(409, "tracking token already issued")

        # W3.2: issuance lives in ``common.tracking_tokens`` so the staff token
        # slip issues the same kind of token through the same code.  A
        # revoked/expired row is replaced; nothing about the contract changed.
        raw = issue_tracking_token_row(session, appointment_id)
        prefix = raw[:8]
        record_audit(session, service="appointment", org_id=appt.organization_id,
            action="pqt.token_issued", target_type="appointment", target_id=appt.id,
            actor_id=auth.user_id, actor_role=auth.role, branch_id=appt.branch_id or "",
            after={"token_prefix": prefix})
        session.commit()
        return TrackingCreateResponse(
            tracking_url=_tracking_url(raw),
            token_prefix=prefix,
            created=True,
        ).dict()
    except HTTPException:
        session.rollback()
        raise
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


@router.post("/appointments/{appointment_id}/tracking-token/revoke")
def revoke_tracking_token(
    appointment_id: str,
    auth: AuthContext = Depends(require_permission("appointment.modify")),
):
    """Staff action: manually revoke an appointment's tracking token."""
    session = SessionFactory()
    try:
        appt = session.query(Appointment).filter(
            Appointment.id == appointment_id,
            Appointment.organization_id == auth.organization_id,
        ).first()
        if not appt:
            raise HTTPException(404, "appointment not found")
        row = revoke_for_appointment(session, appointment_id)
        if not row:
            raise HTTPException(404, "no active tracking token")
        record_audit(session, service="appointment", org_id=appt.organization_id,
            action="pqt.token_revoked", target_type="appointment", target_id=appt.id,
            actor_id=auth.user_id, actor_role=auth.role, branch_id=appt.branch_id or "",
            reason="manual staff revocation")
        session.commit()
        return {"revoked": True}
    except HTTPException:
        session.rollback()
        raise
    finally:
        session.close()


@router.get("/track/{token}", dependencies=[Depends(_rate_limited)])
def get_tracking(token: str):
    """Public PQT page data. 404 for unknown AND revoked tokens (indistinguishable)."""
    if not is_plausible_raw_token(token):
        raise HTTPException(404, "not found")
    session = SessionFactory()
    try:
        row = session.query(TrackingToken).filter(
            TrackingToken.token_hash == token_hash(token)).first()
        # W3.3: unknown, revoked and expired all answer the same 404 - one
        # predicate, so no route can drift into confirming a token once existed.
        if not row or not token_is_servable(row.status):
            raise HTTPException(404, "not found")

        appt = session.query(Appointment).filter(Appointment.id == row.appointment_id).first()
        if not appt:
            raise HTTPException(404, "not found")

        doctor = session.query(Doctor).filter(Doctor.id == appt.doctor_id).first()
        branch = session.query(Branch).filter(Branch.id == appt.branch_id).first()

        q = session.query(QueueEntry).filter(
            QueueEntry.organization_id == appt.organization_id,
            QueueEntry.doctor_id == appt.doctor_id,
            QueueEntry.branch_id == appt.branch_id,
            QueueEntry.date == appt.appointment_date,
            QueueEntry.status.in_(PUBLIC_QUEUE_STATUSES),
        ).order_by(QueueEntry.position).all()

        payload = public_payload(
            appointment=appt,
            doctor_name=doctor.name if doctor else appt.doctor_id,
            branch_name=branch.name if branch else appt.branch_id,
            queue=q,
            average_minutes=int(os.environ.get("AMSDP_AVG_SERVICE_MINUTES", "10")),
        )
        # W3.3: the public page is one of two surfaces handed to a stranger. The
        # builder cannot name a patient, and this refuses to serve it if it ever
        # could - a backstop, not the control.
        leaks = identity_leaks(payload)
        if leaks:                       # pragma: no cover - a programming error
            raise HTTPException(500, "tracking payload refused")

        from fastapi.responses import Response
        body = json.dumps(payload)
        return Response(content=body, media_type="application/json",
                        headers=dict(_NO_CACHE_HEADERS))
    except HTTPException:
        raise
    finally:
        session.close()


@router.get("/track/{token}/qr")
def tracking_qr(token: str):
    """QR code image of the tracking URL (public, token-gated)."""
    if not is_plausible_raw_token(token):
        raise HTTPException(404, "not found")
    session = SessionFactory()
    try:
        row = session.query(TrackingToken).filter(
            TrackingToken.token_hash == token_hash(token)).first()
        # The same predicate as the data route: a revoked or expired card cannot
        # fetch a QR for a page it could no longer read.
        if not row or not token_is_servable(row.status):
            raise HTTPException(404, "not found")
        from fastapi.responses import Response
        from common.qr import qr_png
        # W3.3: the QR encodes the tracking URL and nothing else - the same string
        # the slip draws, produced by the one URL builder.
        return Response(content=qr_png(tracking_url(token)), media_type="image/png",
                        headers=dict(_NO_CACHE_HEADERS))
    except HTTPException:
        raise
    finally:
        session.close()