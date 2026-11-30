"""Organization appointment policy API (owner decisions Q1 and Q5).

Two numbers decide whether a patient who arrives without a booking can be seen,
and they belong to the organization, not to a code constant:

``unscheduled_daily_limit``
    how many outside-session patients one doctor may accept per day;

``allow_unscheduled``
    whether the override is available at all.

The booking path reads them through :func:`common.config.get_appointment_config`
and the audit trail records every change with its before/after values (Q5).
Routes follow the sibling ``notification_config`` surface: prefixed with the
organization, resolved from the token, and a foreign ``org_id`` is a
non-disclosing 404.
"""

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import Optional

from common.audit import record_audit
from common.auth import AuthContext, require_permission
from common.config import (get_appointment_config, get_attendance_config,
                           get_cancellation_config, get_overbooking_config,
                           merge_appointment_config, MAX_UNSCHEDULED_DAILY_LIMIT,
                           MAX_OVERBOOKING_ALLOWANCE, MAX_NO_SHOW_GRACE_MINUTES,
                           MAX_LATE_GRACE_MINUTES,
                           MAX_CANCELLATION_CUTOFF_MINUTES)
from common.database import SessionFactory
from common.models import Branch, Doctor, Organization

router = APIRouter(prefix="/api/v1/orgs/{org_id}/appointment-config",
                   tags=["appointment-config"])


class AppointmentConfigUpdate(BaseModel):
    unscheduled_daily_limit: Optional[int] = None
    allow_unscheduled: Optional[bool] = None
    # --- BR §22 / MP-13: controlled overbooking ---------------------------
    # ``None`` means "leave unchanged" for every field, so a partial update never
    # erases a value the caller did not name.  An empty list / empty string is
    # the explicit way to *clear* a scope dimension, which is why the scope
    # fields accept "" rather than only ``None``.
    overbooking_enabled: Optional[bool] = None
    overbooking_allowance: Optional[int] = None
    overbooking_doctor_ids: Optional[list[str]] = None
    overbooking_branch_id: Optional[str] = None
    overbooking_date_from: Optional[str] = None
    overbooking_date_to: Optional[str] = None
    # --- BR §20/§21 (MP-14) and §19 (MP-15) -------------------------------
    no_show_grace_minutes: Optional[int] = None
    late_grace_minutes: Optional[int] = None
    cancellation_cutoff_minutes: Optional[int] = None


def _scoped_org(auth: AuthContext, org_id: str) -> str:
    """Non-disclosing tenant gate: a foreign organization is 404, not 403."""
    if auth.is_super_admin or auth.organization_id == org_id:
        return org_id
    raise HTTPException(404, "organization not found")


def _org_or_404(session, org_id: str) -> Organization:
    org = session.query(Organization).filter(Organization.id == org_id).first()
    if org is None:
        raise HTTPException(404, "organization not found")
    return org


#: The overbooking fields this endpoint writes, in the flat key form the stored
#: ``appointment_config`` block uses.
OVERBOOKING_KEYS = ("overbooking_enabled", "overbooking_allowance",
                    "overbooking_doctor_ids", "overbooking_branch_id",
                    "overbooking_date_from", "overbooking_date_to")

#: BR §20/§21 and §19 (MP-14, MP-15).  Same rule as the overbooking set: every
#: update writes these too, carrying the current value forward, because
#: :func:`merge_appointment_config` rebuilds the block and would otherwise erase a
#: policy nobody asked to change.
ATTENDANCE_KEYS = ("no_show_grace_minutes", "late_grace_minutes")
CANCELLATION_KEYS = ("cancellation_cutoff_minutes",)


def _day_or_422(value: str, field: str) -> str:
    """``YYYY-MM-DD`` or a 422 — a date bound that cannot be read is not a bound."""
    from datetime import datetime
    text = (value or "").strip()
    if not text:
        return ""
    try:
        return datetime.strptime(text[:10], "%Y-%m-%d").strftime("%Y-%m-%d")
    except (TypeError, ValueError):
        raise HTTPException(422, f"{field} must be YYYY-MM-DD")


def _overbooking_updates(session, org, data: AppointmentConfigUpdate) -> dict:
    """The full ``overbooking_*`` set to store (BR §22.2/§22.3).

    Every key is written on every update, carrying the current effective value
    forward when the caller did not name it.  That is deliberate:
    :func:`merge_appointment_config` rebuilds the block from the *known* unscheduled
    keys, so a partial write that omitted these would silently drop an
    administrator's overbooking policy the first time somebody changed the
    unscheduled limit.

    Scope is validated against **this organization's own** rows — an unknown or
    foreign doctor/branch is a 422, never a silently-inert scope (BR §22.7).
    """
    current = get_overbooking_config(org.config)
    updates = {
        "overbooking_enabled": (current["enabled"]
                                if data.overbooking_enabled is None
                                else bool(data.overbooking_enabled)),
        "overbooking_allowance": (current["allowance"]
                                  if data.overbooking_allowance is None
                                  else data.overbooking_allowance),
        "overbooking_doctor_ids": (current["doctor_ids"]
                                   if data.overbooking_doctor_ids is None
                                   else [d.strip() for d in data.overbooking_doctor_ids
                                         if d and d.strip()]),
        "overbooking_branch_id": (current["branch_id"]
                                  if data.overbooking_branch_id is None
                                  else (data.overbooking_branch_id or "").strip()),
        "overbooking_date_from": (current["date_from"] or ""
                                  if data.overbooking_date_from is None
                                  else data.overbooking_date_from),
        "overbooking_date_to": (current["date_to"] or ""
                                if data.overbooking_date_to is None
                                else data.overbooking_date_to),
    }

    allowance = updates["overbooking_allowance"]
    if not isinstance(allowance, int) or not 1 <= allowance <= MAX_OVERBOOKING_ALLOWANCE:
        raise HTTPException(
            422, "overbooking_allowance must be between 1 and "
                 f"{MAX_OVERBOOKING_ALLOWANCE}")

    doctors = updates["overbooking_doctor_ids"]
    if doctors:
        known = {row[0] for row in session.query(Doctor.id).filter(
            Doctor.organization_id == org.id,
            Doctor.id.in_(doctors)).all()}
        unknown = [d for d in doctors if d not in known]
        if unknown:
            raise HTTPException(
                422, "unknown doctor in overbooking_doctor_ids: "
                     + ", ".join(sorted(unknown)))

    branch = updates["overbooking_branch_id"]
    if branch:
        exists = session.query(Branch.id).filter(
            Branch.organization_id == org.id, Branch.id == branch).first()
        if exists is None:
            raise HTTPException(
                422, "unknown branch in overbooking_branch_id: " + branch)

    date_from = _day_or_422(updates["overbooking_date_from"],
                            "overbooking_date_from")
    date_to = _day_or_422(updates["overbooking_date_to"], "overbooking_date_to")
    if date_from and date_to and date_from > date_to:
        raise HTTPException(
            422, "overbooking_date_from must not be after overbooking_date_to")
    updates["overbooking_date_from"] = date_from
    updates["overbooking_date_to"] = date_to
    return updates


def _attendance_updates(org, data: AppointmentConfigUpdate) -> dict:
    """The no-show and late-arrival graces to store (BR §20.1, §21.1, §21.6).

    Bounds come from :mod:`common.config` — the same constants the reader clamps
    to — so the endpoint cannot accept a number the booking path would then
    quietly change.  ``0`` is a legitimate value for both (BR §21.6 makes zero the
    late-arrival indicator's unconfigured rule).
    """
    current = get_attendance_config(org.config)
    updates = {
        "no_show_grace_minutes": (
            current["no_show_grace_minutes"]
            if data.no_show_grace_minutes is None else data.no_show_grace_minutes),
        "late_grace_minutes": (
            current["late_grace_minutes"]
            if data.late_grace_minutes is None else data.late_grace_minutes),
    }
    if not 0 <= int(updates["no_show_grace_minutes"]) <= MAX_NO_SHOW_GRACE_MINUTES:
        raise HTTPException(
            422, "no_show_grace_minutes must be between 0 and "
                 f"{MAX_NO_SHOW_GRACE_MINUTES}")
    if not 0 <= int(updates["late_grace_minutes"]) <= MAX_LATE_GRACE_MINUTES:
        raise HTTPException(
            422, "late_grace_minutes must be between 0 and "
                 f"{MAX_LATE_GRACE_MINUTES}")
    return updates


def _cancellation_updates(org, data: AppointmentConfigUpdate) -> dict:
    """The cancellation deadline to store (BR §19.1, §19.2, §19.8).

    ``0`` means **no deadline**, which is both the default and BR §19.8's
    "authorised staff may cancel at any time" — so the endpoint must accept zero
    rather than treat it as a missing value.
    """
    current = get_cancellation_config(org.config)
    cutoff = (current["cutoff_minutes"]
              if data.cancellation_cutoff_minutes is None
              else data.cancellation_cutoff_minutes)
    if not 0 <= int(cutoff) <= MAX_CANCELLATION_CUTOFF_MINUTES:
        raise HTTPException(
            422, "cancellation_cutoff_minutes must be between 0 (no deadline) "
                 f"and {MAX_CANCELLATION_CUTOFF_MINUTES}")
    return {"cancellation_cutoff_minutes": int(cutoff)}


@router.get("")
def get_appointment_config_endpoint(
        org_id: str,
        auth: AuthContext = Depends(require_permission("org.read"))):
    """The policy in force, plus who last changed it and when."""
    _scoped_org(auth, org_id)
    session = SessionFactory()
    try:
        org = _org_or_404(session, org_id)
        view = get_appointment_config(org.config)
        stored = (org.config or {}).get("appointment_config") or {}
        view["updated_at"] = stored.get("updated_at", "")
        view["updated_by"] = stored.get("updated_by", "")
        view["max_unscheduled_daily_limit"] = MAX_UNSCHEDULED_DAILY_LIMIT
        # BR §22: the overbooking policy is read through the same reader the
        # booking path uses, so this view cannot advertise a limit that is not in
        # force.  ``max_allowance`` is the platform ceiling (BR §22.2).
        view["overbooking"] = get_overbooking_config(org.config)
        # BR §20/§21 and §19: the same readers the appointment path uses, so the
        # view cannot advertise a grace or a deadline that is not in force.
        view["attendance"] = get_attendance_config(org.config)
        view["cancellation"] = get_cancellation_config(org.config)
        return view
    finally:
        session.close()


@router.put("")
def update_appointment_config_endpoint(
        org_id: str, data: AppointmentConfigUpdate,
        auth: AuthContext = Depends(require_permission("org.manage"))):
    """Change the appointment policy; every change is audited (Q5, BR §22.5)."""
    _scoped_org(auth, org_id)
    if data.unscheduled_daily_limit is not None:
        if not 1 <= data.unscheduled_daily_limit <= MAX_UNSCHEDULED_DAILY_LIMIT:
            raise HTTPException(
                422, "unscheduled_daily_limit must be between 1 and "
                     f"{MAX_UNSCHEDULED_DAILY_LIMIT}")
    touched_overbooking = any(getattr(data, key) is not None
                              for key in OVERBOOKING_KEYS)
    touched_attendance = any(getattr(data, key) is not None
                             for key in ATTENDANCE_KEYS)
    touched_cancellation = any(getattr(data, key) is not None
                               for key in CANCELLATION_KEYS)
    if (data.unscheduled_daily_limit is None and data.allow_unscheduled is None
            and not touched_overbooking and not touched_attendance
            and not touched_cancellation):
        raise HTTPException(422, "no changes supplied")

    session = SessionFactory()
    try:
        org = _org_or_404(session, org_id)
        overbooking = _overbooking_updates(session, org, data)
        attendance = _attendance_updates(org, data)
        cancellation = _cancellation_updates(org, data)
        before = get_appointment_config(org.config)
        before["overbooking"] = get_overbooking_config(org.config)
        before["attendance"] = get_attendance_config(org.config)
        before["cancellation"] = get_cancellation_config(org.config)
        new_config = merge_appointment_config(org.config, {
            "unscheduled_daily_limit": data.unscheduled_daily_limit,
            "allow_unscheduled": data.allow_unscheduled,
            **overbooking, **attendance, **cancellation})
        from datetime import datetime, timezone
        new_config["appointment_config"]["updated_at"] = datetime.now(
            timezone.utc).isoformat()
        new_config["appointment_config"]["updated_by"] = auth.user_id
        org.config = new_config
        after = get_appointment_config(new_config)
        after["overbooking"] = get_overbooking_config(new_config)
        after["attendance"] = get_attendance_config(new_config)
        after["cancellation"] = get_cancellation_config(new_config)
        reasons = ["walk-in / unscheduled capacity policy"]
        if touched_overbooking:
            reasons.append("overbooking policy (BR §22)")
        if touched_attendance:
            reasons.append("no-show / late-arrival grace (BR §20–§21)")
        if touched_cancellation:
            reasons.append("cancellation deadline (BR §19)")
        record_audit(session, service="organization", org_id=org_id,
                     action="appointment_config.updated",
                     target_type="organization", target_id=org_id,
                     actor_id=auth.user_id, actor_role=auth.role,
                     before=before, after=after,
                     reason="; ".join(reasons))
        session.commit()
        view = get_appointment_config(org.config)
        view["updated_at"] = new_config["appointment_config"]["updated_at"]
        view["updated_by"] = auth.user_id
        view["max_unscheduled_daily_limit"] = MAX_UNSCHEDULED_DAILY_LIMIT
        view["overbooking"] = get_overbooking_config(new_config)
        view["attendance"] = get_attendance_config(new_config)
        view["cancellation"] = get_cancellation_config(new_config)
        return view
    except HTTPException:
        session.rollback(); raise
    except Exception:
        session.rollback(); raise
    finally:
        session.close()
