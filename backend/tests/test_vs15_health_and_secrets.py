"""VS-15 — health probes fail closed, tokens are redacted, dev secrets refuse production.

`VS-15` acceptance criterion 5:

> Health and readiness endpoints respond correctly with dependencies up, and
> fail closed with dependencies down.

and the secret-redaction half of criterion 4.  Everything here is proved without
a database: the readiness probe's dependency is replaced by a stub that raises
(down) or succeeds (up), which is exactly the two states the criterion names —
a probe that answered 200 while ``SELECT 1`` failed would be the defect.

The last test is a real subprocess: with ``AMSDP_ENV=production`` and no
``AMSDP_JWT_SECRET``, importing ``common.auth`` must refuse rather than fall
back to the development key (``common/auth.py:296-305``).
"""

import logging
import os
import subprocess
import sys

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import common.health as health                                    # noqa: E402
from common.denial_audit import safe_path                         # noqa: E402
from common.log_redaction import TokenRedactionFilter             # noqa: E402

BACKEND = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class _DownEngine:
    """A database that refuses every connection."""

    def connect(self):
        raise RuntimeError(
            "could not connect to host=192.168.68.108 port=5433 dbname=amsdp")


class _UpEngine:
    """A database that answers ``SELECT 1``."""

    class _Connection:
        def __enter__(self):
            return self

        def __exit__(self, *exc):
            return False

        def execute(self, _statement):
            return 1

    def connect(self):
        return self._Connection()


def _client():
    app = FastAPI()
    health.install_health(app, "vs15-demo")
    return TestClient(app)


def test_liveness_answers_without_touching_the_database(monkeypatch):
    monkeypatch.setattr(health, "engine", _DownEngine())
    response = _client().get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "service": "vs15-demo"}


def test_readiness_fails_closed_when_the_database_is_down(monkeypatch):
    monkeypatch.setattr(health, "engine", _DownEngine())
    response = _client().get("/health/ready")
    assert response.status_code == 503
    assert response.json() == {"detail": "database unavailable"}
    body = response.text.lower()
    for leaked in ("192.168", "5433", "amsdp", "psycopg", "password"):
        assert leaked not in body, f"the refusal echoed driver detail: {leaked}"


def test_readiness_reports_ready_when_the_database_answers(monkeypatch):
    monkeypatch.setattr(health, "engine", _UpEngine())
    response = _client().get("/health/ready")
    assert response.status_code == 200
    assert response.json() == {"status": "ready", "service": "vs15-demo"}


def test_a_tracking_token_is_redacted_from_a_log_record():
    token = "A" * 32
    record = logging.LogRecord(
        name="uvicorn.access", level=logging.INFO, pathname=__file__, lineno=1,
        msg="GET /api/v1/track/%s 200", args=(token,), exc_info=None)
    TokenRedactionFilter().filter(record)
    rendered = record.getMessage()
    assert token not in rendered, rendered
    assert "/api/v1/track/REDACTED" in rendered, rendered


def test_an_opaque_path_segment_is_redacted_before_it_is_stored():
    token = "t" * 40
    redacted = safe_path(f"/api/v1/track/{token}")
    assert token not in redacted
    assert redacted == "/api/v1/track/{redacted}"
    assert safe_path("/api/v1/queue") == "/api/v1/queue"


def test_production_refuses_to_start_without_a_configured_secret():
    environment = dict(os.environ)
    environment.pop("AMSDP_JWT_SECRET", None)
    environment["AMSDP_ENV"] = "production"
    environment["PYTHONPATH"] = BACKEND
    result = subprocess.run(
        [sys.executable, "-c", "import common.auth"],
        capture_output=True, text=True, env=environment, cwd=BACKEND,
        timeout=60)
    assert result.returncode != 0, "production imported the development key"
    assert "AMSDP_JWT_SECRET" in result.stderr, result.stderr[-300:]
