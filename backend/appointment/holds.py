"""VS-07 — expiring booking holds.

A *booking hold* is an appointment in ``AWAITING_CONFIRMATION`` that carries
``hold_expires_at``.  While the hold is live the appointment occupies its seat
exactly like any other active booking (``AWAITING_CONFIRMATION`` is in
``APPOINTMENT_ACTIVE_STATUSES``); the existing lifecycle ends it by confirming
(``CONFIRMED``) or by cancelling / rescheduling it.

What this module adds is the third ending: **the clock runs out**.
:func:`expire_due_holds` finds holds whose instant has passed and cancels them
with the reason ``hold_expired`` — appending to ``status_history``, writing one
append-only ``appointment.hold.expired`` audit row per hold with the system
actor, revoking tracking access and releasing the seat through the same
``common.capacity.release_seat`` every other closing transition uses.

Two callers keep the promise honest:

* the booking write path calls :func:`expire_due_holds` for its tenant after
  taking the doctor lock, so a lapsed hold can never block the patient asking
  next; and
* :class:`HoldSweep` is the in-process loop (the VS-04-FU-01 shape) that
  expires rows even when nobody is booking, so a stored status does not lie
  while the screen is closed.

The availability read also excludes a lapsed hold from occupancy by predicate
(``scheduling.main.get_available_slots``), so it never publishes stale
occupancy between sweeps.  Nothing here decides policy: the caller passes
``now`` when it has a clock to inject, and every decision uses UTC.
"""

import asyncio
import logging
import os
from datetime import datetime, timedelta, timezone

from common.capacity import release_seat
from common.database import SessionFactory
from common.models import Appointment
from common.audit import record_audit
from common.tracking_tokens import revoke_for_appointment

logger = logging.getLogger(__name__)

#: The status a hold lives in, and the status expiry moves it to.
HOLD_STATUS = "AWAITING_CONFIRMATION"
EXPIRED_STATUS = "CANCELLED"

#: The reason written into ``status_history`` and the audit row.
HOLD_EXPIRED_REASON = "hold_expired"

#: The actor recorded on a system-driven expiry (never a staff user).
SYSTEM_ACTOR = "system"

#: Hold length bounds and the default used when the caller names none.
DEFAULT_HOLD_MINUTES = 30
MIN_HOLD_MINUTES = 1
MAX_HOLD_MINUTES = 24 * 60

#: Sweep interval, overridable by environment and clamped like the settlement sweep.
DEFAULT_INTERVAL_SECONDS = 30.0
INTERVAL_ENV = "AMSDP_HOLD_SWEEP_INTERVAL_SECONDS"
MIN_INTERVAL_SECONDS = 1.0
MAX_INTERVAL_SECONDS = 3600.0


def hold_deadline(hold_minutes, *, now=None) -> datetime:
    """The instant a hold placed at *now* lapses (UTC, timezone-aware)."""
    minutes = (DEFAULT_HOLD_MINUTES if hold_minutes is None
               else int(hold_minutes))
    if minutes < MIN_HOLD_MINUTES or minutes > MAX_HOLD_MINUTES:
        raise ValueError(
            f"hold_minutes must be between {MIN_HOLD_MINUTES} and "
            f"{MAX_HOLD_MINUTES}")
    anchor = now or datetime.now(timezone.utc)
    if anchor.tzinfo is None:
        anchor = anchor.replace(tzinfo=timezone.utc)
    return anchor + timedelta(minutes=minutes)


def expire_due_holds(session, *, now=None, organization_id=None,
                     doctor_id=None) -> dict:
    """Cancel every hold whose instant has passed; return what was expired.

    The rows are ordered by ``(hold_expires_at, id)`` so two sweeps, or a sweep
    and a booking, touch rows in one deterministic order — the same property
    that keeps a deadlock out of the capacity claim.  The caller owns the
    transaction (the booking route commits with its booking; the sweep commits
    its own pass).
    """
    anchor = now or datetime.now(timezone.utc)
    if anchor.tzinfo is None:
        anchor = anchor.replace(tzinfo=timezone.utc)
    query = session.query(Appointment).filter(
        Appointment.status == HOLD_STATUS,
        Appointment.hold_expires_at.isnot(None),
        Appointment.hold_expires_at <= anchor)
    if organization_id:
        query = query.filter(Appointment.organization_id == organization_id)
    if doctor_id:
        query = query.filter(Appointment.doctor_id == doctor_id)
    rows = query.order_by(Appointment.hold_expires_at, Appointment.id).all()
    expired = []
    for appt in rows:
        history = list(appt.status_history or [])
        history.append({"from": appt.status, "to": EXPIRED_STATUS,
                        "reason": HOLD_EXPIRED_REASON, "actor": SYSTEM_ACTOR,
                        "at": str(anchor)})
        appt.status_history = history
        appt.status = EXPIRED_STATUS
        record_audit(session, service="appointment",
                     org_id=appt.organization_id,
                     action="appointment.hold.expired",
                     target_type="appointment", target_id=appt.id,
                     actor_id=SYSTEM_ACTOR, actor_role="system",
                     branch_id=appt.branch_id or "",
                     before={"status": HOLD_STATUS,
                             "hold_expires_at": str(appt.hold_expires_at)},
                     after={"status": EXPIRED_STATUS},
                     reason=HOLD_EXPIRED_REASON)
        revoke_for_appointment(session, appt.id, reason="hold expired")
        release_seat(session, appt.id)
        expired.append(appt.id)
    return {"expired": len(expired), "appointment_ids": expired}


def sweep_once(*, now=None) -> dict:
    """One pass in its own session: expire, commit, answer the counts."""
    session = SessionFactory()
    try:
        result = expire_due_holds(session, now=now)
        session.commit()
        return result
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


def configured_interval() -> float:
    """The sweep interval in seconds: environment override, clamped, else 30."""
    raw = (os.environ.get(INTERVAL_ENV) or "").strip()
    if not raw:
        return DEFAULT_INTERVAL_SECONDS
    try:
        value = float(raw)
    except ValueError:
        logger.warning("ignoring a non-numeric %s; using %.0f s",
                       INTERVAL_ENV, DEFAULT_INTERVAL_SECONDS)
        return DEFAULT_INTERVAL_SECONDS
    return min(max(value, MIN_INTERVAL_SECONDS), MAX_INTERVAL_SECONDS)


class HoldSweep:
    """One guarded background loop over the due booking holds."""

    def __init__(self, *, interval=None, expire=None, clock=None):
        self.interval = (configured_interval() if interval is None
                         else float(interval))
        self._expire = expire or (lambda: sweep_once())
        self._clock = clock or (lambda: datetime.now(timezone.utc))
        self.started_at = None
        self.last_success_at = None
        self.last_result = None
        self.consecutive_failures = 0
        self._task = None

    def run_once(self) -> dict:
        """Perform one pass.  Never raises: a failure is counted and logged."""
        try:
            result = dict(self._expire() or {})
        except Exception:
            self.consecutive_failures += 1
            logger.exception(
                "hold_sweep event=failed consecutive_failures=%s",
                self.consecutive_failures)
            return {"expired": 0, "failures": 1}
        self.last_success_at = self._clock()
        self.consecutive_failures = 0
        self.last_result = result
        expired = int(result.get("expired") or 0)
        if expired:
            logger.info("hold_sweep event=completed expired=%s", expired)
        return result

    async def _run(self):
        self.started_at = self._clock()
        while True:
            await asyncio.to_thread(self.run_once)
            await asyncio.sleep(self.interval)

    def start(self):
        """Start the loop if it is not already running (idempotent)."""
        if self._task is None or self._task.done():
            self._task = asyncio.create_task(self._run())
        return self._task

    async def stop(self):
        """Cancel the loop and wait for it — a clean shutdown on app stop."""
        task, self._task = self._task, None
        if task is None:
            return
        task.cancel()
        try:
            await task
        except asyncio.CancelledError:
            pass

