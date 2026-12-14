"""Liveness and readiness endpoints shared by every backend service.

Sequence 4 finding SEQ4-DEPLOY-D2: nothing in the stack could tell whether a
service was actually up, so ``docker compose`` had no application-tier start
order and an orchestrator (compose, Render, k8s) had no way to restart a wedged
container.  M8 §12 lists ``/health`` endpoints as an M8-D item; this module is
that item, installed identically by all eight services.

Two endpoints, deliberately separate:

``GET /health``
    Liveness only — the process is running and its ASGI app responds.  It must
    not touch the database: a database outage is not a reason to restart a web
    process, and restarting one would only add connection churn.

``GET /health/ready``
    Readiness — the service can serve requests, which for AMSDP means the shared
    PostgreSQL is reachable (``SELECT 1``).  Compose gates dependent services on
    this, so a container is only wired into the network once it can answer.

Both are unauthenticated by design (a healthcheck cannot hold a token) and leak
nothing but the service name: no tenant ids, no version strings, no DSN, no
error detail from the database.
"""

from fastapi import FastAPI, HTTPException
from sqlalchemy import text

from .database import engine


def install_health(app: FastAPI, service: str,
                   extra_ready=None) -> None:
    """Register ``/health`` and ``/health/ready`` on *app* for *service*.

    ``extra_ready`` is an optional zero-argument callable returning a small
    dict that is merged into the readiness body (VS-04-FU-01 uses it for the
    role-settlement sweep's staleness signal).  It must never decide readiness:
    Product Owner decision `O-VS04FU01-4` says a stalled background job is
    *warned about*, not turned into an outage — the readiness answer stays the
    database check, so a settlement failure cannot take the service out of
    rotation.  A failure inside the callable is swallowed and the field is
    simply absent; the payload carries counts and timestamps only, never a
    tenant id, a DSN or a credential.
    """

    @app.get("/health", include_in_schema=False)
    def health():                                            # noqa: D401
        return {"status": "ok", "service": service}

    @app.get("/health/ready", include_in_schema=False)
    def health_ready():
        try:
            with engine.connect() as connection:
                connection.execute(text("SELECT 1"))
        except Exception:
            # Never echo the driver error: it can contain host/user/db names.
            raise HTTPException(503, "database unavailable")
        body = {"status": "ready", "service": service}
        if extra_ready is not None:
            try:
                detail = extra_ready()
            except Exception:                            # pragma: no cover
                detail = None
            if detail:
                body.update(detail)
        return body
