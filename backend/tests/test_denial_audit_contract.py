"""MP-46 / Q-2 — the denial contract, asserted **without a database**.

``test_denial_audit.py`` proves the same contract on the real stack, but every one
of its tests needs PostgreSQL for the trail.  MP-46's evidence requirements —
*how many rows*, *which fields*, *no duplicate generic row*, *no secrets or forged
identity* — are properties of two pure pieces of code: ``denial_record`` (payload
construction) and ``DenialAuditMiddleware`` (the single recording site).  This
module pins those two down with no session at all, so the contract keeps its
guard on a host where the database is unavailable (B-5).

It deliberately does **not** claim that a row reaches PostgreSQL: the persistence
half stays in ``test_denial_audit.py`` and is BLOCKED while B-5 is open.
"""

import logging
import os
import sys
from datetime import datetime, timedelta, timezone

import jwt
import pytest
from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from common import auth as auth_module                                    # noqa: E402
from common import denial_audit                                           # noqa: E402
from common.denial_audit import (DENIAL_ACTION, DOMAIN_DENIAL_HEADER,      # noqa: E402
                                 DenialAuditMiddleware, denial_record,
                                 safe_path)

ORG = "mp46-contract-org"
OTHER_ORG = "mp46-contract-other-org"
BRANCH = "mp46-contract-branch"
ACTOR = "mp46-contract-actor"


def _token(org=ORG, branch=BRANCH, role="receptionist", sub=ACTOR,
           hours=2, secret=None):
    payload = {"sub": sub, "org": org, "branch": branch, "role": role,
               "exp": int((datetime.now(timezone.utc)
                           + timedelta(hours=hours)).timestamp())}
    return jwt.encode(payload, secret or auth_module._SECRET,
                      algorithm=auth_module._ALGO)


def _scope(method="PATCH", path="/api/v1/queue/displays/mp46-disp",
           token=None, request_id=None, query=b"", extra_headers=()):
    """The smallest ASGI scope ``denial_record`` reads."""
    headers = []
    if token:
        headers.append((b"authorization", f"Bearer {token}".encode("latin-1")))
    if request_id:
        headers.append((b"x-request-id", request_id.encode("latin-1")))
    headers.extend(extra_headers)
    return {"type": "http", "method": method, "path": path,
            "query_string": query, "headers": headers}



# ---------------------------------------------------------------------------
# The payload: who, what, and never the credential
# ---------------------------------------------------------------------------

CONTRACT_KEYS = {"service", "org_id", "branch_id", "action", "target_type",
                 "target_id", "actor_id", "actor_role", "after", "reason"}


def test_a_verified_token_attributes_the_denial_to_its_own_tenant():
    record = denial_record("queuing", _scope(token=_token()), 403)
    assert record["service"] == "queuing"
    assert record["org_id"] == ORG
    assert record["branch_id"] == BRANCH
    assert record["actor_id"] == ACTOR
    assert record["actor_role"] == "receptionist"
    assert record["action"] == DENIAL_ACTION
    assert record["target_type"] == "http_request"
    assert record["target_id"] == "PATCH /api/v1/queue/displays/mp46-disp"
    assert record["after"] == {"status": 403}
    assert record["reason"] == "denied status=403"


def test_the_payload_has_exactly_the_contract_keys():
    """A field added later must be a deliberate edit here, not a silent leak."""
    assert set(denial_record("queuing", _scope(token=_token()), 403)) == \
        CONTRACT_KEYS


def test_nothing_is_written_without_a_token():
    """No verified identity means no tenant — the row goes to the log instead."""
    assert denial_record("queuing", _scope(), 403) is None
    assert denial_record("queuing", _scope(token="not-a-jwt"), 403) is None


def test_a_forged_signature_writes_nothing():
    """A forged ``org`` claim must never choose which trail a row lands in."""
    forged = _token(org=OTHER_ORG, secret="not-the-platform-key")
    assert denial_record("queuing", _scope(token=forged), 403) is None


def test_an_expired_token_writes_nothing():
    assert denial_record("queuing", _scope(token=_token(hours=-1)), 403) is None


def test_the_credential_and_the_query_string_are_never_recorded():
    token = _token()
    record = denial_record(
        "queuing",
        _scope(token=token, query=b"patient_id=p-1&token=leak-me",
               extra_headers=((b"cookie", b"session=leak-me"),)),
        403)
    rendered = repr(record)
    assert token not in rendered
    assert "leak-me" not in rendered
    assert "patient_id" not in rendered


def test_a_token_in_the_path_is_redacted_before_it_is_stored():
    token_like = "a1b2c3d4e5f6a7b8c9d0"
    record = denial_record(
        "patient", _scope(method="GET", path=f"/api/v1/track/{token_like}",
                          token=_token()), 404)
    assert record["target_id"] == "GET /api/v1/track/{redacted}"
    assert token_like not in repr(record)
    assert safe_path("/api/v1/audit/organization/mp46-contract-org") == \
        "/api/v1/audit/organization/mp46-contract-org"


def test_the_request_id_is_optional_and_bounded():
    absent = denial_record("queuing", _scope(token=_token()), 403)
    assert "request_id" not in absent["after"]
    bounded = denial_record(
        "queuing", _scope(token=_token(), request_id="r" * 500), 422)
    assert len(bounded["after"]["request_id"]) == 64
    assert bounded["after"]["status"] == 422


# ---------------------------------------------------------------------------
# The middleware: one denial, one row — and the marker never leaves the server
# ---------------------------------------------------------------------------

@pytest.fixture()
def harness(monkeypatch):
    """A tiny service wrapped in the real middleware, with both sinks recorded."""
    recorded = []
    logged = []
    monkeypatch.setattr(
        denial_audit, "record_denial",
        lambda service, scope, status: recorded.append(
            (service, scope.get("method"), scope.get("path"), status)))
    monkeypatch.setattr(
        denial_audit, "log_denial",
        lambda service, scope, status: logged.append(
            (service, scope.get("path"), status)))

    app = FastAPI()

    @app.get("/allowed")
    def allowed():
        return {"ok": True}

    @app.get("/refused")
    def refused():
        raise HTTPException(403, "not permitted")

    @app.patch("/domain")
    def domain():
        # What ``queuing/displays.py`` does once its own row is committed.
        raise HTTPException(403, "not permitted",
                            headers={DOMAIN_DENIAL_HEADER: "queue.display.denied"})

    @app.get("/missing")
    def missing():
        raise HTTPException(404, "not found")

    @app.get("/invalid")
    def invalid():
        raise HTTPException(422, "bad filter")

    @app.get("/anonymous")
    def anonymous():
        raise HTTPException(401, "no token")

    @app.get("/broken")
    def broken():
        raise RuntimeError("boom")

    client = TestClient(DenialAuditMiddleware(app, service="contract"),
                        raise_server_exceptions=False)
    return client, recorded, logged


def test_a_refusal_records_exactly_one_row(harness):
    client, recorded, _ = harness
    assert client.get("/refused").status_code == 403
    assert recorded == [("contract", "GET", "/refused", 403)]


def test_a_domain_denial_suppresses_the_generic_row(harness):
    """Two rows for one refusal is the duplicate MP-46 must never produce."""
    client, recorded, _ = harness
    response = client.patch("/domain")
    assert response.status_code == 403
    assert recorded == []


def test_the_domain_marker_never_reaches_the_client(harness):
    client, _, _ = harness
    response = client.patch("/domain")
    assert DOMAIN_DENIAL_HEADER not in {k.lower() for k in response.headers}
    assert all("amsdp-denial-audit" not in k.lower() for k in response.headers)


def test_a_cross_tenant_miss_records_one_row_and_adds_no_header(harness):
    client, recorded, _ = harness
    response = client.get("/missing")
    assert response.status_code == 404
    assert recorded == [("contract", "GET", "/missing", 404)]
    assert all("amsdp-denial-audit" not in k.lower() for k in response.headers)


def test_validation_is_recorded(harness):
    client, recorded, _ = harness
    assert client.get("/invalid").status_code == 422
    assert recorded == [("contract", "GET", "/invalid", 422)]


def test_an_allowed_request_records_nothing(harness):
    client, recorded, logged = harness
    assert client.get("/allowed").status_code == 200
    assert recorded == [] and logged == []


def test_a_server_error_is_not_a_denial(harness):
    client, recorded, logged = harness
    assert client.get("/broken").status_code == 500
    assert recorded == [] and logged == []


def test_an_anonymous_denial_is_logged_not_stored(harness):
    """``audit_events.organization_id`` is NOT NULL: 401 has no tenant to name."""
    client, recorded, logged = harness
    assert client.get("/anonymous").status_code == 401
    assert recorded == []
    assert logged == [("contract", "/anonymous", 401)]


def test_two_denials_are_two_rows_not_one(harness):
    client, recorded, _ = harness
    client.get("/refused")
    client.get("/missing")
    assert recorded == [("contract", "GET", "/refused", 403),
                        ("contract", "GET", "/missing", 404)]


def test_the_logged_denial_keeps_the_path_shape_only(caplog):
    """The 401 stream line must not carry the credential either."""
    token = _token()
    scope = _scope(path="/api/v1/queue/displays/mp46-disp", token=token)
    with caplog.at_level(logging.WARNING, logger="amsdp.denial_audit"):
        denial_audit.log_denial("contract", scope, 401)
    assert token not in caplog.text
    assert "PATCH /api/v1/queue/displays/mp46-disp" in caplog.text

