"""VS-04-FU-01 — the in-process role-settlement sweep.

`VS-04` §8.5 recorded the first gap this closes: a scheduled role change became
*recorded* only when a role route happened to run, so for a person who never
opened the staff-roles screen nothing moved the slot, wrote the ``activated``
history row or updated the ``staff_users`` projection.  (The second gap — the
token's role claim — is closed at the authorisation boundary in
``common.auth``.)

What runs here is deliberately small:

* one background task in the ``identity`` service, started from the app's
  lifespan, every **30 seconds** by default (``AMSDP_ROLE_SETTLEMENT_INTERVAL_
  SECONDS`` overrides it; the value is clamped to 1–3600 s);
* each pass calls ``identity.staff_admin.settle_due_assignments()``, which
  selects only ``status = 'scheduled' AND effective_from <= now()`` — the
  indexed due query — and settles each due pair through the existing,
  idempotent ``settle_assignments``.

Product Owner answers this implements (`O-VS04FU01-4`):

* **No per-activation audit event.**  The append-only history row
  ``settle_assignments`` already writes is the record; the sweep adds none.
* **The loop survives failures.**  A failing pass is logged, counted in a
  consecutive-failure counter and the loop continues to the next tick; it is
  never allowed to die silently.
* **A staleness signal, not a failed readiness.**  :meth:`SettlementSweep.status`
  reports ``last_success_at``, ``consecutive_failures``, ``failing`` and
  ``stale``; ``identity`` publishes it beside the ordinary readiness answer, and
  it never turns ``/health/ready`` into a 503 (a settlement failure must not take
  the service out of rotation).
* **One log line per non-zero pass**, carrying counts and a duration only — no
  tenant id, staff id or credential.

The task writes no audit row and takes no input from any request; it can only
activate a row whose instant has already arrived, so it can never bring a change
forward.  Under several replicas it is safe: every replica settles what it sees
and the partial unique index refuses a second slot holder.
"""

import asyncio
import logging
import os
from datetime import datetime, timezone

try:                                        # imported as ``identity.settlement``
    from .staff_admin import settle_due_assignments
except ImportError:                         # imported as top-level ``settlement``
    from staff_admin import settle_due_assignments

logger = logging.getLogger(__name__)

#: Product Owner decision `O-VS04FU01-4`: 30–60 s bounds the lag without load.
DEFAULT_INTERVAL_SECONDS = 30.0
INTERVAL_ENV = "AMSDP_ROLE_SETTLEMENT_INTERVAL_SECONDS"
MIN_INTERVAL_SECONDS = 1.0
MAX_INTERVAL_SECONDS = 3600.0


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



class SettlementSweep:
    """One guarded background loop over the due scheduled assignments.

    The class holds the loop's observable state (``started_at``,
    ``last_success_at``, ``consecutive_failures``) so the same object that runs
    the sweep answers :meth:`status` for the readiness payload — one source for
    "is the sweep alive and fresh", with no second global to drift.
    """

    def __init__(self, *, interval=None, settle=None, clock=None):
        self.interval = (configured_interval() if interval is None
                         else float(interval))
        self._settle = settle or (lambda: settle_due_assignments())
        self._clock = clock or (lambda: datetime.now(timezone.utc))
        self.started_at = None
        self.last_success_at = None
        self.last_result = None
        self.consecutive_failures = 0
        self._task = None

    # -- one pass ---------------------------------------------------------

    def run_once(self) -> dict:
        """Perform one pass.  Never raises: a failure is counted and logged."""
        started = self._clock()
        try:
            result = dict(self._settle() or {})
        except Exception:
            self.consecutive_failures += 1
            logger.exception(
                "role_settlement_sweep event=failed consecutive_failures=%s",
                self.consecutive_failures)
            return {"pairs": 0, "activated": 0, "failures": 1}
        finished = self._clock()
        self.last_success_at = finished
        self.consecutive_failures = 0
        self.last_result = result
        activated = int(result.get("activated") or 0)
        failures = int(result.get("failures") or 0)
        if activated or failures:
            logger.info(
                "role_settlement_sweep event=completed pairs=%s activated=%s "
                "failures=%s duration_ms=%.1f",
                int(result.get("pairs") or 0), activated, failures,
                max(0.0, (finished - started).total_seconds()) * 1000.0)
        return result

    # -- the loop ---------------------------------------------------------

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

    # -- the signal -------------------------------------------------------

    def status(self, now=None) -> dict:
        """Counts and timestamps only — what the readiness payload may carry."""
        moment = now or self._clock()
        last = self.last_success_at
        age = None if last is None else max(0.0, (moment - last).total_seconds())
        # Three missed ticks (or 90 s, whichever is longer) is stale: one slow
        # pass or a brief database hiccup is not reported as a fault.
        threshold = max(self.interval * 3.0, 90.0)
        if age is None:
            elapsed = (None if self.started_at is None
                       else (moment - self.started_at).total_seconds())
            stale = elapsed is not None and elapsed > threshold
        else:
            stale = age > threshold
        return {
            "running": bool(self._task is not None and not self._task.done()),
            "interval_seconds": self.interval,
            "last_success_at": last.isoformat() if last is not None else None,
            "consecutive_failures": self.consecutive_failures,
            "failing": self.consecutive_failures > 0,
            "stale": bool(stale),
        }
