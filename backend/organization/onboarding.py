"""VS-03 — self-service organisation onboarding, replay-safe.

A prospective organisation submits *one* request and receives *one* tenant with
its first Org Admin, even when the requester retries over an unreliable
connection.  `POB-17` states the semantics; this module is the only place that
implements them.

The shape of the guarantee, stated once:

* **The idempotency key is the arbiter.**  ``onboarding_requests.idempotency_key``
  is unique, so the *database* decides which of twenty concurrent identical
  submissions wins.  The losers block on the unique index, then read the winner's
  committed row and answer with its stored body — the same bytes the first caller
  received, because the body is stored rather than recomputed.
* **Provisioning is one transaction.**  The organisation, its optional first
  branch, the Org Admin's staff row, that person's membership, the idempotency
  record and the audit event commit together or not at all.  A failure at any
  point leaves no ownerless tenant *and no key claiming one* — so the retry the
  caller makes after a ``500`` provisions the tenant properly, which is what
  makes "retry after a timeout" safe in the direction that matters.
* **A denial is audited outside the rolled-back effect.**  A ``409`` writes no
  business row, so its audit event is committed on its own (the two audit
  classes architecture `JR-08` requires).  A replay that provisions nothing is
  *not* a second outcome and is not audited again: the original outcome was
  audited once, and "exactly once" is about the outcome, not the HTTP attempt.
* **Duplicates do not disclose.**  A taken organisation code and a taken
  username are answered with the *same* status and the *same* sentence, because
  differing answers would turn this public route into an existence oracle
  (`VS-03` P9).

Nothing here reads a token: onboarding is the one act performed by someone who
has no principal yet, so the new tenant's identity comes from the request and
the first administrator's scope comes from the tenant just created.
"""

import hashlib
import json
import re
import uuid
from datetime import datetime, timezone
from typing import Optional

import bcrypt
from fastapi import APIRouter, Header, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from sqlalchemy import func
from sqlalchemy.exc import IntegrityError

from common.audit import record_audit
from common.config import ORG_TYPE_DEFAULT, ORG_TYPES, normalise_org_type
from common.database import SessionFactory
from common.models import (
    Branch, OnboardingRequest, Organization, StaffMembership, StaffUser,
)

router = APIRouter(tags=["onboarding"])

#: The roles `POB-21` treats as administering an organisation.  ``branch_admin``
#: is deliberately absent: it administers a branch, so the one-managed-
#: organisation rule does not apply to it.
MANAGED_ROLES = frozenset({"org_admin", "amsdp_admin"})

_ORG_CODE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]{1,49}$")
_USERNAME = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{2,59}$")
#: One sentence for every "that already exists" refusal, so the answer cannot be
#: used to tell which of the two it was (P9).
_DUPLICATE = ("this request cannot be completed with the details supplied; "
              "sign in if you already have an account")
_KEY_MISMATCH = ("this idempotency key was first used with a different request; "
                 "submit the original request or use a new key")


class FirstAdmin(BaseModel):
    """The person who will administer the new organisation."""

    username: str
    password: str
    display_name: str
    mobile: Optional[str] = None
    email: Optional[str] = None
    locale: str = "bn"


class FirstBranch(BaseModel):
    name: str
    #: Optional: a first branch may be created with a code derived from its name,
    #: because the code is part of the display URL and a Bangla-only name has no
    #: ASCII code in it.
    code: Optional[str] = None
    address: str = ""
    phone: Optional[str] = None


class OnboardingRequestCreate(BaseModel):
    organization_name: str
    organization_code: str
    facility_type: str = ORG_TYPE_DEFAULT
    address: str = ""
    admin: FirstAdmin
    branch: Optional[FirstBranch] = None


def _canonical_payload(data: OnboardingRequestCreate) -> str:
    """The request as the idempotency hash sees it.

    Sorted keys, no insignificant whitespace, Unicode preserved: two submissions
    that mean the same thing must hash the same, and a submission that differs
    only in key order must not be treated as a different request.
    """
    return json.dumps(data.dict(), sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False)


def payload_hash(data: OnboardingRequestCreate) -> str:
    return hashlib.sha256(_canonical_payload(data).encode("utf-8")).hexdigest()


def _clean_key(raw: Optional[str]) -> str:
    """Validate the ``Idempotency-Key`` header.

    The bound matches the column, so a key the database cannot store is a
    ``422`` before anything is attempted.  The minimum is a guard against the
    trivially colliding key a buggy client sends (``""``, ``"1"``).
    """
    key = (raw or "").strip()
    if len(key) < 8 or len(key) > 120:
        raise HTTPException(
            422, "Idempotency-Key header is required and must be 8-120 characters")
    return key


def _clean_org_type(value: str) -> str:
    slug = normalise_org_type(value)
    if not slug:
        raise HTTPException(
            422, "facility_type must be one of " + ", ".join(ORG_TYPES))
    return slug


def _clean_branch_code(raw: Optional[str], name: str) -> str:
    """The branch code: as given, or derived conservatively from the name."""
    code = (raw or "").strip()
    if code:
        if not _ORG_CODE.match(code):
            raise HTTPException(
                422, "branch code must be 2-50 letters, digits, '-' or '_'")
        return code
    ascii_word = re.sub(r"[^A-Za-z0-9]+", "", name or "").upper()
    return ascii_word[:40] or "HQ"


def _validate(data: OnboardingRequestCreate) -> None:
    if not data.organization_name.strip():
        raise HTTPException(422, "organization_name is required")
    if not _ORG_CODE.match(data.organization_code.strip()):
        raise HTTPException(
            422, "organization_code must be 2-50 letters, digits, '-' or '_', "
                 "starting with a letter or digit")
    if not _USERNAME.match(data.admin.username.strip()):
        raise HTTPException(
            422, "admin.username must be 3-60 letters, digits, '.', '-' or '_'")
    if len(data.admin.password or "") < 8:
        raise HTTPException(422, "admin.password must be at least 8 characters")
    if not data.admin.display_name.strip():
        raise HTTPException(422, "admin.display_name is required")
    if data.branch is not None and not data.branch.name.strip():
        raise HTTPException(422, "branch.name is required when a branch is sent")


def _now():
    return datetime.now(timezone.utc)


def _response_body(record: OnboardingRequest) -> dict:
    """Reproduce the stored first answer, adding nothing the store lacks."""
    body = dict(record.response or {})
    body.setdefault("organization_id", record.organization_id)
    body.setdefault("first_branch_id", record.first_branch_id)
    body.setdefault("admin_user_id", record.admin_staff_user_id)
    body.setdefault("outcome", record.outcome)
    return body


class _Duplicate(Exception):
    """A code or username the request cannot be completed with.

    Raised as a *type* rather than answered in place, because the caller has to
    decide one thing first: whether the collision was the idempotency key (a
    race, answer with the winner's result) or a business field (a refusal that
    must be audited outside the rolled-back transaction).  The exception carries
    nothing — the same sentence is sent either way, so its message is not a
    channel.
    """


def _create_admin_membership(session, *, org, branch_id, data, password_hash) -> StaffUser:
    """Create the first Org Admin and their membership.

    This is deliberately a single, named function: it is the **fault-injection
    seam**.  `VS-03` P7.4 requires proof that a failure mid-provision leaves no
    ownerless tenant, and the honest way to prove it is to make *this* step fail
    after the organisation row has been flushed and assert the whole transaction
    disappears — not to simulate the failure in a comment.

    ``managed=True`` is what `POB-21` enforces through
    ``uq_staff_managed_membership``: the person who administers this new
    organisation may not administer another one at the same time.
    """
    user = StaffUser(
        id=str(uuid.uuid4()),
        organization_id=org.id,
        branch_id=branch_id,
        username=data.admin.username.strip(),
        password_hash=password_hash,
        display_name=data.admin.display_name.strip(),
        role="org_admin",
        email=(data.admin.email or None),
        mobile=(data.admin.mobile or None),
        locale=(data.admin.locale or "bn"),
        status="active",
    )
    session.add(user)
    session.flush()
    session.add(StaffMembership(
        id=str(uuid.uuid4()),
        staff_user_id=user.id,
        organization_id=org.id,
        branch_id=branch_id,
        role="org_admin",
        managed=True,
        status="active",
    ))
    session.flush()
    return user


def _provision(session, *, data: OnboardingRequestCreate, key: str,
               digest: str) -> OnboardingRequest:
    """Create the tenant and its idempotency record in the caller's transaction.

    Order matters and is the reason the failure test means something:

    1. duplicate pre-checks (deterministic answers for the ordinary case);
    2. the organisation row, flushed so its id exists for what follows;
    3. the optional first branch;
    4. the first Org Admin and their managed membership;
    5. one ``organization.onboarded`` audit event;
    6. the ``onboarding_requests`` row, carrying the response to reproduce.

    Nothing commits here.  The caller commits once, so an exception raised by step
    4 — or by anything else — takes steps 2–6 with it.
    """
    code = data.organization_code.strip()
    if session.query(Organization.id).filter(
            func.lower(Organization.code) == code.lower()).first():
        raise _Duplicate()
    if session.query(StaffUser.id).filter(
            func.lower(StaffUser.username) == data.admin.username.strip().lower()
    ).first():
        raise _Duplicate()

    org = Organization(
        id=str(uuid.uuid4()),
        name=data.organization_name.strip(),
        code=code,
        facility_type=_clean_org_type(data.facility_type),
        address=data.address or "",
    )
    session.add(org)
    session.flush()

    branch = None
    if data.branch is not None:
        branch = Branch(
            id=str(uuid.uuid4()),
            organization_id=org.id,
            name=data.branch.name.strip(),
            code=_clean_branch_code(data.branch.code, data.branch.name.strip()),
            address=data.branch.address or "",
            phone=(data.branch.phone or None),
        )
        session.add(branch)
        session.flush()

    password_hash = bcrypt.hashpw(
        data.admin.password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
    user = _create_admin_membership(
        session, org=org, branch_id=(branch.id if branch else None),
        data=data, password_hash=password_hash)

    body = {
        "organization_id": org.id,
        "organization_code": org.code,
        "first_branch_id": branch.id if branch else None,
        "admin_user_id": user.id,
        "admin_username": user.username,
        "outcome": "provisioned",
        "provisioned_at": _now().isoformat(),
    }
    record_audit(
        session, service="organization", org_id=org.id,
        action="organization.onboarded", target_type="organization",
        target_id=org.id,
        # There is no authenticated principal at onboarding: the actor is the
        # requester, and the row must say so rather than invent a user id.
        actor_id="self-service", actor_role="requester",
        branch_id=(branch.id if branch else ""),
        after={"name": org.name, "code": org.code,
               "facility_type": org.facility_type,
               "admin_username": user.username,
               "first_branch_code": branch.code if branch else None},
        reason="self-service onboarding",
    )
    record = OnboardingRequest(
        id=str(uuid.uuid4()),
        idempotency_key=key,
        payload_hash=digest,
        outcome="provisioned",
        organization_id=org.id,
        first_branch_id=(branch.id if branch else None),
        admin_staff_user_id=user.id,
        response=body,
        completed_at=_now(),
    )
    session.add(record)
    session.flush()
    return record


def _audit_refusal(session, *, key: str, reason: str,
                   org_id: Optional[str] = None,
                   code: Optional[str] = None,
                   username: Optional[str] = None) -> None:
    """Record a refused onboarding attempt and commit it on its own.

    Q-2/`JR-08`: the *effect* of a provisioning is audited inside the transaction
    that produces it, and a *denial* is audited outside the transaction it
    refuses — otherwise the rollback would take the refusal's own evidence with
    it.  This function is the outside half.

    ``audit_events.organization_id`` is NOT NULL, so the tenant is resolved from
    the record the request collided with: the organisation whose code was taken,
    the organisation that owns the username, or the organisation the existing
    idempotency key produced.  When none of those exist there is genuinely no
    tenant to attribute the refusal to, and it is written to
    ``platform_audit_events`` (O-SaaS-2) rather than inventing one.
    """
    resolved = org_id
    if not resolved and code:
        row = session.query(Organization.id).filter(
            func.lower(Organization.code) == code.lower()).first()
        resolved = row[0] if row else None
    if not resolved and username:
        row = session.query(StaffUser.organization_id).filter(
            func.lower(StaffUser.username) == username.lower()).first()
        resolved = row[0] if row else None

    payload = {"idempotency_key": key, "reason": reason, "outcome": "rejected"}
    if resolved:
        record_audit(
            session, service="organization", org_id=resolved,
            action="onboarding.rejected", target_type="onboarding_request",
            target_id=key, actor_id="self-service", actor_role="requester",
            after=payload, reason=reason)
    else:
        from common.audit import record_platform_audit
        record_platform_audit(
            session, service="organization", action="onboarding.rejected",
            target_type="onboarding_request", target_id=key,
            actor_id="self-service", actor_role="requester",
            after=payload, reason=reason)
    session.commit()


@router.post("/api/v1/onboarding/requests", status_code=201)
def create_onboarding_request(
    data: OnboardingRequestCreate,
    idempotency_key: Optional[str] = Header(None, alias="Idempotency-Key"),
):
    """Provision one organisation, exactly once, for one idempotency key.

    * first submission → ``201`` with the provisioned identifiers;
    * replay of the **same** payload with the same key → ``200`` with the
      *original* body (``Idempotency-Replayed: true``), creating nothing;
    * same key, **different** payload → ``409``, creating nothing, audited;
    * a taken organisation code or username → ``409`` with the same sentence for
      both, creating nothing, audited;
    * the same key submitted concurrently → one ``201`` for the winner and
      ``200`` for every loser, all carrying the winner's identifiers.

    The race path is the interesting one.  The loser's ``INSERT`` blocks on
    ``uq_onboarding_idempotency_key`` until the winner commits, then raises
    ``IntegrityError``; the handler rolls back, re-reads the *committed* winner
    and answers from its stored body.  If the collision was a business
    constraint instead, no key row exists and the refusal is the duplicate
    answer.  No branch of this function turns a duplicate into a ``500``.
    """
    _validate(data)
    key = _clean_key(idempotency_key)
    digest = payload_hash(data)

    session = SessionFactory()
    replay: Optional[dict] = None
    created: Optional[dict] = None
    conflict: Optional[str] = None
    try:
        existing = session.query(OnboardingRequest).filter(
            OnboardingRequest.idempotency_key == key).first()
        if existing is not None:
            if existing.payload_hash == digest and existing.outcome == "provisioned":
                replay = _response_body(existing)
            else:
                _audit_refusal(
                    session, key=key, org_id=existing.organization_id,
                    reason="idempotency key reused with a different payload")
                conflict = _KEY_MISMATCH
        else:
            try:
                record = _provision(session, data=data, key=key, digest=digest)
                session.commit()
                created = _response_body(record)
            except _Duplicate:
                session.rollback()
                _audit_refusal(
                    session, key=key,
                    code=data.organization_code.strip(),
                    username=data.admin.username.strip(),
                    reason="duplicate organisation code or username")
                conflict = _DUPLICATE
            except IntegrityError:
                session.rollback()
                winner = session.query(OnboardingRequest).filter(
                    OnboardingRequest.idempotency_key == key).first()
                if winner is not None:
                    if (winner.payload_hash == digest
                            and winner.outcome == "provisioned"):
                        replay = _response_body(winner)
                    else:
                        _audit_refusal(
                            session, key=key, org_id=winner.organization_id,
                            reason="idempotency key reused with a different "
                                   "payload (concurrent)")
                        conflict = _KEY_MISMATCH
                else:
                    _audit_refusal(
                        session, key=key,
                        code=data.organization_code.strip(),
                        username=data.admin.username.strip(),
                        reason="duplicate organisation code or username (concurrent)")
                    conflict = _DUPLICATE
    finally:
        session.close()

    if conflict:
        raise HTTPException(409, conflict)
    if replay is not None:
        return JSONResponse(status_code=200, content=replay,
                            headers={"Idempotency-Replayed": "true"})
    return JSONResponse(status_code=201, content=created)
