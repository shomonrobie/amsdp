"""D-PICK-1 — a retired branch may not host new operational work.

The Product Owner retired the stray duplicate ``Uttara Branch``
(``907face5-2ae0-4e26-9830-81773292ecfb``) on 2026-12-06 by setting its
``status`` to ``inactive``.  Retiring a row is not the same thing as making it
unusable: before this module **nothing in the clinical services read
``branches.status`` at all**, so an inactive branch stayed a nameable target for a
new clinic session, a new booking or a new queue entry.  The retirement would have
changed a label and nothing else.

What this module enforces
-------------------------
One rule, one place, and it is a *write* rule:

* a session whose token carries a branch that has been retired may keep **reading**
  (its history stays visible — ``.clinerules`` §3's "do not make historical records
  inaccessible"), and
* may not perform a **new operational action** in that branch.

The refusal is a **403**, not a 404.  Nothing about another tenant's identifier is
being disclosed — the answer is about the caller's own session branch, which is
exactly the case ``common.auth._reject_unpermitted_doctor_branch`` already answers
with 403 ("the caller's own session, so there is nothing to disclose and nothing to
hide").  403 is also in ``common.denial_audit.DENIAL_STATUSES``, so every refusal is
written to the audit trail by the existing middleware — the denial is recorded,
never swallowed (§3).  See the installation-order rule below.

Where it is installed, and where it deliberately is not
-------------------------------------------------------
``install_operating_branch_guard(app, service)`` wraps a service's ASGI app the way
``install_denial_audit`` does, and is called from the three services that create or
change operational rows:

======================  ===============================================
service                 new work it would otherwise accept
======================  ===============================================
``appointment``         bookings, walk-ins, check-in, status changes
``queuing``             queue entries, calls, reordering
``scheduling``          schedules and clinic sessions
======================  ===============================================

**Not installed in ``organization`` or ``identity``, on purpose:**

* ``organization`` owns the *repair* path — ``PATCH /api/v1/branches/{id}`` is how
  an administrator reactivates a branch or renames it.  Guarding it would mean a
  session stuck on a retired branch could not fix the very row that stranded it.
* ``identity`` issues the token.  Login must still succeed (a retired branch's
  token still reads), and ``POST /api/v1/staff/session/branch`` is the *explicit
  selection* the interface asks for — the branches it may switch to come from
  ``common.branch_scope.permitted_branches``, which already excludes retired ones,
  so a retired branch is refused there with the non-disclosing 404.

Installation order
-------------------
Call this **before** ``install_denial_audit(app, service)``.  Starlette runs the
most recently added middleware first, so the denial-audit wrapper stays outermost
and records the guard's 403.  Installing it afterwards would answer the request one
layer above the recorder and lose the audit row (§3 — denials are recorded).

What it is not
--------------
Not an authorization boundary of its own: it never decides *whether* a caller may
act, only that a retired branch is not an operating target for new work.  Every
route's own permission, tenant, branch-scope and doctor-scope checks still run, and
the route's own branch lookups still answer an unknown identifier with the
non-disclosing 404.  A request with no verifiable token is passed through
untouched, so this module can never turn a 401 into a 403.
"""

import logging

from fastapi import HTTPException
from starlette.concurrency import run_in_threadpool
from starlette.responses import JSONResponse

from .auth import decode_token
from .branch_scope import branch_is_operating
from .database import SessionFactory

logger = logging.getLogger("amsdp.operating_branch")

#: HTTP methods that create or change rows.  A read is never refused here.
MUTATING_METHODS = frozenset({"POST", "PUT", "PATCH", "DELETE"})

#: The status of the refusal.  403 — about the caller's own session (§ above).
DENIAL_STATUS = 403

#: The sentence the interface shows.  Kept identical to the service-side wording
#: ``branch_scope.require_operating_branch`` uses for a *named* target.
DENIAL_DETAIL = "branch is not active"


def _bearer_claims(scope) -> dict:
    """Claims of a **verified** bearer token, or ``{}``.

    Signature and expiry are checked by :func:`common.auth.decode_token`, the same
    function the denial-audit middleware uses for attribution, so only claims the
    platform itself issued are ever acted on.  Anything unverifiable yields ``{}``
    and the request proceeds to the route, which answers 401.
    """
    raw = ""
    for key, value in scope.get("headers") or []:
        if key.lower() == b"authorization":
            raw = value.decode("latin-1").strip()
            break
    if not raw.lower().startswith("bearer "):
        return {}
    try:
        claims = decode_token(raw[7:].strip())
    except HTTPException:
        return {}
    except Exception:                                    # pragma: no cover
        return {}
    return claims if isinstance(claims, dict) else {}


def _is_operating(branch_id: str) -> bool:
    """The branch's status, read on its own short-lived session."""
    session = SessionFactory()
    try:
        return branch_is_operating(session, branch_id)
    finally:
        session.close()


class OperatingBranchMiddleware:
    """ASGI middleware: refuse a *write* whose session branch was retired."""

    def __init__(self, app, service: str = ""):
        self.app = app
        self.service = service

    async def __call__(self, scope, receive, send):
        if scope.get("type") != "http":
            await self.app(scope, receive, send)
            return
        method = (scope.get("method") or "GET").upper()
        if method not in MUTATING_METHODS:
            await self.app(scope, receive, send)
            return
        claim = str(_bearer_claims(scope).get("branch") or "").strip()
        if not claim:
            await self.app(scope, receive, send)
            return
        # One indexed read per mutating request.  A read failure is deliberately
        # *not* turned into a 403: an unreachable database is not a retired
        # branch, and answering 403 would write a denial row that says something
        # untrue.  The raise surfaces as it would have from the route's own query.
        operating = await run_in_threadpool(_is_operating, claim)
        if operating:
            await self.app(scope, receive, send)
            return
        logger.info("refused %s %s: branch %s is not active",
                    method, scope.get("path") or "/", claim)
        response = JSONResponse({"detail": DENIAL_DETAIL},
                                status_code=DENIAL_STATUS)
        await response(scope, receive, send)


def install_operating_branch_guard(app, service: str) -> None:
    """Register :class:`OperatingBranchMiddleware` on *app* for *service*.

    One call per clinical service, next to ``install_health`` and **before**
    ``install_denial_audit`` (see the module docstring's installation-order rule).
    """
    app.add_middleware(OperatingBranchMiddleware, service=service)
