"""AMSDP Scheduling Service — BR §14–§15.

PostgreSQL-backed with auth. Supports time-slot, serial, and hybrid models.
"""

from fastapi import FastAPI, HTTPException, Query, Depends
from pydantic import BaseModel, field_validator, model_validator
from typing import Optional
from datetime import date, datetime, timezone
from sqlalchemy import func, or_

from common.database import SessionFactory
from common.models import Schedule, Branch, Doctor, DoctorBranch, ScheduleBlock
from common.auth import (AuthContext, require_any_permission, require_permission,
                         branch_accessible)
from common.audit import record_audit
from common.branch_scope import is_operating_status
from common.health import install_health
from common.denial_audit import install_denial_audit
# D-PICK-1: a write whose session branch has been retired is refused (403), and
# installed *before* the denial-audit wrapper so that refusal is recorded.
from common.operating_branch import install_operating_branch_guard
# AMSDP-APPT-RELIABILITY — one slot arithmetic for both services (F-03/F-15/F-16).
from common.slots import MIN_SLOT_DURATION, slot_starts, to_minutes
# MP-16 — one definition of "this booking falls inside a blocked period".
from common.schedule_blocks import first_covering, window_label

app = FastAPI(title="AMSDP Scheduling Service")
install_health(app, "scheduling")
install_operating_branch_guard(app, "scheduling")
# Q-2: every 403/404/422 answered by this service is written to the audit trail.
install_denial_audit(app, "scheduling")

#: Statuses that occupy a slot (BR §23.7).  Declared once so the availability
#: read and the appointment write path cannot disagree about what "booked" means.
ACTIVE_BOOKING_STATUSES = ("BOOKED", "AWAITING_CONFIRMATION", "CONFIRMED",
                           "CHECKED_IN", "IN_QUEUE")

# AMSDP-FACILITY-DOCTOR-01 — recurring clinic sessions with a chamber.  They
# project into ``schedules.slot_templates``, so the calendar keeps its contract.
try:
    # ``_effective_from`` is D-6's single implementation (O-P2-1): the container
    # route, session create and session update all judge a request-supplied date
    # through it, so "the facility operating day" has exactly one definition here
    # and cannot drift into a second, laxer one.
    from .sessions import (router as sessions_router, apply_doctor_scope,
                           require_doctor_scope, _effective_from)
except ImportError:                                   # script-mode import
    from sessions import (router as sessions_router, apply_doctor_scope,  # type: ignore
                          require_doctor_scope, _effective_from)
app.include_router(sessions_router)
# MP-16 / BR §15 — blocked dates and periods, with their own audit events.
try:
    from .blocks import router as blocks_router
except ImportError:                                   # script-mode import
    from blocks import router as blocks_router        # type: ignore
app.include_router(blocks_router)
# DR-WORK-04 — a doctor's leave/availability request and its review.  Approval
# writes an ordinary block above, so this router adds a workflow, not a second
# definition of availability.
try:
    from .requests import router as requests_router
except ImportError:                                   # script-mode import
    from requests import router as requests_router    # type: ignore
app.include_router(requests_router)



class SlotTemplate(BaseModel):
    """One recurring window of clinic hours — the definition of a slot (BR §23.3).

    Validated here instead of trusted downstream (finding F-14): readers used to
    parse these strings themselves, so a stored ``"9:00"`` turned the
    availability read into a 500 and the calendar day into an empty column.
    """

    day_of_week: int
    start_time: str
    end_time: str
    slot_duration_minutes: int = 15
    max_patients: int = 4

    @field_validator("day_of_week")
    @classmethod
    def _valid_day(cls, value: int) -> int:
        if not 0 <= int(value) <= 6:
            raise ValueError("day_of_week must be 0..6 (0 = Monday)")
        return int(value)

    @field_validator("start_time", "end_time")
    @classmethod
    def _valid_clock(cls, value: str) -> str:
        text = (value or "").strip()
        if to_minutes(text) is None:
            raise ValueError("must be HH:MM in 24-hour zero-padded form")
        return text

    @field_validator("slot_duration_minutes")
    @classmethod
    def _valid_duration(cls, value: int) -> int:
        if int(value) < MIN_SLOT_DURATION:
            raise ValueError(f"slot_duration_minutes must be at least {MIN_SLOT_DURATION}")
        return int(value)

    @field_validator("max_patients")
    @classmethod
    def _valid_capacity(cls, value: int) -> int:
        if int(value) < 1:
            raise ValueError("max_patients must be at least 1")
        return int(value)

    @model_validator(mode="after")
    def _ordered_window(self):
        if to_minutes(self.end_time) <= to_minutes(self.start_time):
            raise ValueError("end_time must be later than start_time")
        return self

class ScheduleCreate(BaseModel):
    doctor_id: str
    organization_id: str
    branch_id: str
    effective_from: str = ""
    effective_to: Optional[str] = None
    slot_templates: list[SlotTemplate] = []
    appointment_model: str = "time_slot"

class ScheduleUpdate(BaseModel):
    slot_templates: Optional[list[SlotTemplate]] = None
    appointment_model: Optional[str] = None
    effective_from: Optional[str] = None
    effective_to: Optional[str] = None
    status: Optional[str] = None


def _schedule_to_dict(s):
    return {"id": s.id, "doctor_id": s.doctor_id,
        "organization_id": s.organization_id, "branch_id": s.branch_id,
        "appointment_model": s.appointment_model or "time_slot",
        "effective_from": str(s.effective_from) if s.effective_from else "",
        "effective_to": str(s.effective_to) if s.effective_to else "",
        "slot_templates": s.slot_templates or [],
        "status": s.status or "active",
        "created_at": str(s.created_at) if s.created_at else "",
    }

def _capacity_map(templates) -> dict:
    """``{(day, start, end): max_patients}`` for a template list.

    Owner decision Q5 asks for capacity changes to be auditable with accurate
    before/after values.  Comparing the raw JSON lists would report "the
    templates changed" for a reordered list and would not say *which* window's
    capacity moved, so the audit event carries this derived map instead.
    """
    from common.slots import normalise_template
    out = {}
    for template in templates or []:
        normal = normalise_template(template)
        if normal is None:
            continue
        out[f"{normal['day_of_week']} {normal['start_time']}-{normal['end_time']}"] = \
            normal["max_patients"]
    return out


def _capacity_changes(before_templates, after_templates) -> dict:
    """Windows whose capacity changed between two template lists."""
    before, after = _capacity_map(before_templates), _capacity_map(after_templates)
    changes = {}
    for key in sorted(set(before) | set(after)):
        if before.get(key) != after.get(key):
            changes[key] = {"from": before.get(key), "to": after.get(key)}
    return changes


def _optional_date(value, field: str):
    """Parse an optional ``YYYY-MM-DD``, refusing instead of swallowing (F-13).

    The previous ``except: pass`` silently dropped a mistyped ``effective_from``,
    which widened the schedule to open-ended and made a bounded schedule accept
    bookings it was never meant to accept.
    """
    text = (value or "").strip()
    if not text:
        return None
    try:
        return datetime.strptime(text, "%Y-%m-%d").date()
    except ValueError:
        raise HTTPException(422, f"{field} must be a valid YYYY-MM-DD date")


@app.post("/api/v1/schedules", status_code=201)
def create_schedule(
    data: ScheduleCreate,
    # AMSDP-SCHED-MULTI-DIM-01 / owner decision D-1: a schedule is the container
    # a clinic session lives in, and the front desk's narrow
    # ``schedule.session.create`` cannot publish a session without one.  The
    # capability therefore reaches this route, and the guard below keeps what it
    # may create to the **empty** container.
    auth=Depends(require_any_permission("schedule.*", "schedule.session.create")),
):
    import uuid
    session = SessionFactory()
    try:
        ef = _optional_date(data.effective_from, "effective_from")
        et = _optional_date(data.effective_to, "effective_to")
        if ef and et and et < ef:
            raise HTTPException(422, "effective_to must not be earlier than effective_from")
        # D-1, narrowly scoped.  A caller without ``schedule.manage`` may create
        # only the empty container: no published hours, no effective dates, no
        # appointment-model change.  Creating it grants no availability — a
        # schedule with no session and no template books nothing — and every
        # session written into it is still validated one at a time by
        # ``create_session``.  Anything else in the body is a 403, so the narrow
        # capability cannot be used to declare clinic hours directly.
        if not auth.has_capability("schedule.manage"):
            if (data.slot_templates
                    or (data.effective_from or "").strip()
                    or (data.effective_to or "").strip()
                    or (data.appointment_model or "time_slot") != "time_slot"):
                raise HTTPException(403, "insufficient permissions")
        # P0-6: enforce branch scope.  organization_id comes from the token
        # (never the body).  The caller must be authorized for the target
        # branch, and the doctor + branch must belong to the caller's
        # organization.  Doctor multi-branch scheduling is preserved: a doctor
        # may be scheduled at any branch in the same organization.
        if not branch_accessible(auth, data.branch_id):
            raise HTTPException(404, "not found")
        # DR-SCOPE-02: a caller may only schedule a doctor inside their own doctor
        # scope.  For the clinical roles this is the assignment list; for
        # administrators no confinement applies, so multi-branch scheduling is
        # unaffected.
        require_doctor_scope(auth, data.doctor_id)
        doctor = session.query(Doctor).filter(
            Doctor.id == data.doctor_id,
            Doctor.organization_id == auth.organization_id).first()
        if not doctor:
            raise HTTPException(404, "doctor not found")
        branch = session.query(Branch).filter(
            Branch.id == data.branch_id,
            Branch.organization_id == auth.organization_id).first()
        if not branch:
            raise HTTPException(404, "branch not found")
        # D-PICK-1 (Product Owner approval, 2026-12-06): a retired branch is not an
        # operating target for *new* work.  Head Office identity and the D-PICK-4
        # distinction are untouched — this is the branch the schedule would be filed
        # into, and a schedule is the container a clinic session lives in.  The
        # refusal is 422 (the request named a branch that cannot accept new work)
        # and the service-wide denial-audit middleware records it.
        if not is_operating_status(branch.status):
            raise HTTPException(422, "branch is not active")
        # D-6 (owner decision **O-P2-1**, approved 2026-12-04): the facility
        # operating day is the floor for a date the *client supplies* here too.
        # Before this, a container could be created with ``effective_from`` in the
        # past — the session route refused it and the container route did not, so
        # one fact had two answers and the laxer one was reachable.
        #
        # Two deliberate limits:
        #
        # * **Nothing is supplied, nothing is invented.**  ``effective_from``
        #   absent or empty stays absent: the stored value is ``None``, exactly as
        #   before, and no date is filled in on the operator's behalf.  This is
        #   what keeps the receptionist's empty container (PO condition,
        #   2026-12-04) byte-for-byte what it was — and on that path a supplied
        #   date is already a 403 above, so the front desk never reaches this
        #   branch at all.
        # * **Only a request value is judged.**  The judgement uses the
        #   authenticated organization, never the body's ``organization_id``, so a
        #   spoofed tenant cannot pick a friendlier time zone for the floor.
        if ef is not None:
            ef = _effective_from(data.effective_from, "effective_from",
                                 session, auth.organization_id)
        # PO condition on the empty-container extension (approved 2026-12-04): the
        # narrow capability may create a container **only for a doctor assigned to
        # the authenticated branch**.  The administrative path is unchanged — an
        # administrator may still prepare a schedule before the assignment exists,
        # because ``create_session`` refuses the session with 422 until it does —
        # but the front desk may not use the container route as a way to reach a
        # doctor it cannot schedule.  Same message and status as the session path,
        # so the two answers to one fact cannot drift apart.
        if not auth.has_capability("schedule.manage"):
            assigned = session.query(DoctorBranch).filter(
                DoctorBranch.doctor_id == data.doctor_id,
                DoctorBranch.branch_id == data.branch_id,
                DoctorBranch.status == "active").first()
            if assigned is None:
                raise HTTPException(
                    422, "doctor is not assigned to this branch; assign the "
                         "branch first")
        # F-12: an inactive doctor must not become schedulable.  The employment
        # state is the gate; registration state is a separate question and is
        # left to the doctor service.
        if (doctor.status or "active").lower() != "active":
            raise HTTPException(422, "doctor is not active and cannot be scheduled")
        s = Schedule(id=str(uuid.uuid4()), doctor_id=data.doctor_id,
            organization_id=auth.organization_id, branch_id=data.branch_id,
            appointment_model=data.appointment_model, effective_from=ef,
            effective_to=et, slot_templates=[t.model_dump() for t in data.slot_templates])
        session.add(s)
        session.flush()
        # F-12: schedule creation is a tenant-affecting change with no trail.
        record_audit(session, service="scheduling", org_id=auth.organization_id,
                     action="schedule.created", target_type="schedule",
                     target_id=s.id, actor_id=auth.user_id, actor_role=auth.role,
                     branch_id=s.branch_id, after=_schedule_to_dict(s))
        session.commit()
        return _schedule_to_dict(s)
    except Exception:
        session.rollback(); raise
    finally:
        session.close()

# WPA-1 F-2.3 / VS-01 criterion 1: the ten scheduling reads used to require
# nothing but a valid token, so every role in the tenant — the assistant
# included — could enumerate every doctor's timetable, every leave block with
# its reason, and the organization's whole schedule-change queue.  They now
# declare ``schedule.read``, the capability the matrix already carried for them.
# The handler's tenant, branch and doctor scope checks are unchanged and still
# run in every handler: this asks *may you read schedules at all*, it does not
# replace the narrower questions that follow.
@app.get("/api/v1/schedules")
def search_schedules(doctor_id: str = Query(None), branch_id: str = Query(None),
                     auth=Depends(require_permission("schedule.read"))):
    """Schedules the caller may read — branch scope *and* doctor scope.

    DR-SCOPE-02: before this, a doctor holding ``schedule.read`` could list every
    doctor's schedule in their branch by omitting ``doctor_id`` (or open a
    colleague's schedule directly).  BR §7.4 says "their own schedule"; the
    appointment reads have enforced that since DR-SCOPE-01, and this read now asks
    the same question.  A colleague's ``doctor_id`` is a non-disclosing 404.
    """
    session = SessionFactory()
    try:
        q = session.query(Schedule).filter(Schedule.organization_id == auth.organization_id)
        if branch_id:
            # 8.2: validate the caller-supplied branch against authenticated
            # scope so a branch-scoped actor cannot list another branch's
            # schedules.  org_admin retains organization-wide access.
            if not branch_accessible(auth, branch_id):
                raise HTTPException(404, "not found")
            q = q.filter(Schedule.branch_id == branch_id)
        elif not auth.is_super_admin and not auth.is_org_admin and auth.branch_id:
            # RBAC-R2: branch-scoped users only see their own branch's
            # schedules even when branch_id is omitted.
            q = q.filter(Schedule.branch_id == auth.branch_id)
        q = apply_doctor_scope(q, auth, doctor_id, Schedule.doctor_id)
        return [_schedule_to_dict(s) for s in q.all()]
    finally:
        session.close()

@app.get("/api/v1/schedules/{schedule_id}")
def get_schedule(schedule_id: str,
                 auth=Depends(require_permission("schedule.read"))):
    session = SessionFactory()
    try:
        s = session.query(Schedule).filter(Schedule.id == schedule_id,
            Schedule.organization_id == auth.organization_id).first()
        # DR-SCOPE-02: the message is the same one `require_doctor_scope` raises,
        # so an unknown id and a colleague's id are byte-identical answers.
        if not s: raise HTTPException(404, "not found")
        # RBAC-R2: verify the caller may access the schedule's stored branch.
        if not branch_accessible(auth, s.branch_id):
            raise HTTPException(404, "not found")
        # DR-SCOPE-02: and that it is one of *their* doctors' schedules.
        require_doctor_scope(auth, s.doctor_id)
        return _schedule_to_dict(s)
    finally:
        session.close()

@app.patch("/api/v1/schedules/{schedule_id}")
def update_schedule(schedule_id: str, data: ScheduleUpdate,
                    auth=Depends(require_permission("schedule.*"))):
    session = SessionFactory()
    try:
        s = session.query(Schedule).filter(Schedule.id == schedule_id,
            Schedule.organization_id == auth.organization_id).first()
        if not s: raise HTTPException(404)
        # RBAC-R2: verify the caller may modify this schedule's stored branch.
        # Request-body values cannot override authenticated scope.
        if not branch_accessible(auth, s.branch_id):
            raise HTTPException(404)
        require_doctor_scope(auth, s.doctor_id)
        if data.slot_templates is not None:
            templates = [t.model_dump() for t in data.slot_templates]
        else:
            templates = None
        ef = (_optional_date(data.effective_from, "effective_from")
              if data.effective_from is not None else None)
        et = (_optional_date(data.effective_to, "effective_to")
              if data.effective_to is not None else None)
        before = _schedule_to_dict(s)
        if templates is not None:
            s.slot_templates = templates
        if data.appointment_model is not None: s.appointment_model = data.appointment_model
        if data.effective_from is not None: s.effective_from = ef
        if data.effective_to is not None: s.effective_to = et
        if s.effective_from and s.effective_to and s.effective_to < s.effective_from:
            raise HTTPException(422, "effective_to must not be earlier than effective_from")
        if data.status is not None: s.status = data.status
        session.flush()
        # F-12: the trail records what the schedule was, not only what it became.
        record_audit(session, service="scheduling", org_id=auth.organization_id,
                     action="schedule.updated", target_type="schedule",
                     target_id=s.id, actor_id=auth.user_id, actor_role=auth.role,
                     branch_id=s.branch_id, before=before, after=_schedule_to_dict(s))
        # Q5: activation/deactivation, effective-date changes, template changes and
        # capacity changes each get their own event, with the *specific* values
        # that moved.  The generic ``schedule.updated`` above stays as the
        # complete before/after record; these are the events an operator or an
        # auditor searches for without diffing JSON.
        after = _schedule_to_dict(s)
        if before["status"] != after["status"]:
            record_audit(session, service="scheduling", org_id=auth.organization_id,
                         action="schedule.status_change", target_type="schedule",
                         target_id=s.id, actor_id=auth.user_id, actor_role=auth.role,
                         branch_id=s.branch_id,
                         before={"status": before["status"]},
                         after={"status": after["status"]},
                         reason="activation/deactivation")
        if ((before["effective_from"], before["effective_to"]) !=
                (after["effective_from"], after["effective_to"])):
            record_audit(session, service="scheduling", org_id=auth.organization_id,
                         action="schedule.effective_dates_changed",
                         target_type="schedule", target_id=s.id,
                         actor_id=auth.user_id, actor_role=auth.role,
                         branch_id=s.branch_id,
                         before={"effective_from": before["effective_from"],
                                 "effective_to": before["effective_to"]},
                         after={"effective_from": after["effective_from"],
                                "effective_to": after["effective_to"]})
        if before["slot_templates"] != after["slot_templates"]:
            record_audit(session, service="scheduling", org_id=auth.organization_id,
                         action="schedule.templates_changed", target_type="schedule",
                         target_id=s.id, actor_id=auth.user_id, actor_role=auth.role,
                         branch_id=s.branch_id,
                         before={"windows": _capacity_map(before["slot_templates"])},
                         after={"windows": _capacity_map(after["slot_templates"])})
            changes = _capacity_changes(before["slot_templates"],
                                        after["slot_templates"])
            if changes:
                record_audit(session, service="scheduling",
                             org_id=auth.organization_id,
                             action="schedule.capacity_change",
                             target_type="schedule", target_id=s.id,
                             actor_id=auth.user_id, actor_role=auth.role,
                             branch_id=s.branch_id,
                             before={"capacity": {k: v["from"] for k, v in changes.items()}},
                             after={"capacity": {k: v["to"] for k, v in changes.items()}},
                             reason="slot capacity")
        session.commit()
        return _schedule_to_dict(s)
    except Exception:
        session.rollback(); raise
    finally:
        session.close()
@app.get("/api/v1/schedules/{schedule_id}/available-slots")
def get_available_slots(schedule_id: str, date_str: str = Query(...),
                         auth=Depends(require_permission("schedule.read"))):
    """Available slots for one day, counted per slot window (F-15).

    Three defects lived here.  Every template was published on every weekday
    (``day_of_week`` was ignored), an inactive or out-of-range schedule still
    advertised free slots, and ``booked`` counted only appointments whose
    ``start_time`` equalled the slot start — so a 09:07 booking left the 09:00
    slot looking free while occupying it.  Occupancy is now read once per
    doctor/day and bucketed through ``common.slots.slot_window``, the same
    arithmetic the write path enforces (F-03), so the published number and the
    enforced number cannot disagree.
    """
    from common.models import Appointment, Organization
    from common.config import get_queue_config, reserved_for_capacity
    from common.slots import slot_starts, templates_for_date
    session = SessionFactory()
    try:
        sched = session.query(Schedule).filter(Schedule.id == schedule_id,
            Schedule.organization_id == auth.organization_id).first()
        if not sched: raise HTTPException(404)
        # RBAC-R2: verify the caller may inspect this schedule's stored branch.
        if not branch_accessible(auth, sched.branch_id):
            raise HTTPException(404)
        # DR-SCOPE-02: published availability is that doctor's availability, so it
        # is inside the same scope as the schedule itself.
        require_doctor_scope(auth, sched.doctor_id)
        org = session.query(Organization).filter(
            Organization.id == sched.organization_id).first()
        qcfg = get_queue_config(org.config if org else None)
        try:
            target = datetime.strptime(date_str, "%Y-%m-%d").date()
        except ValueError:
            # Named, not bare: a bare ``except`` here would also swallow a
            # programming error and report it to the caller as a bad date.
            raise HTTPException(422, "invalid date, use YYYY-MM-DD")
        payload = {"date": date_str, "schedule_id": schedule_id,
            "doctor_id": sched.doctor_id,
            "appointment_model": sched.appointment_model,
            "walk_in_reserve_mode": qcfg["walk_in_reserve_mode"],
            "walk_in_reserve_value": qcfg["walk_in_reserve_value"],
            # MP-16: present on *every* answer, including the early returns below
            # (an inactive or out-of-range schedule), so a client never has to
            # branch on whether the key exists.
            "blocked_periods": [],
            "blocked_slot_count": 0,
            "slots": []}
        # An inactive schedule stores no hours, and a day outside the effective
        # range was never open — both used to publish a full grid of free slots.
        if (sched.status or "active").lower() != "active":
            return payload
        if sched.effective_from and target < sched.effective_from:
            return payload
        if sched.effective_to and target > sched.effective_to:
            return payload

        # VS-07: a booking hold whose instant has passed no longer occupies a
        # seat, even before the expiry sweep has moved its row to CANCELLED.
        now_utc = datetime.now(timezone.utc)
        occupancy = session.query(Appointment.start_time, func.count()).filter(
            Appointment.doctor_id == sched.doctor_id,
            Appointment.appointment_date == target,
            Appointment.status.in_(ACTIVE_BOOKING_STATUSES),
            or_(Appointment.status != "AWAITING_CONFIRMATION",
                Appointment.hold_expires_at.is_(None),
                Appointment.hold_expires_at > now_utc),
            Appointment.start_time.isnot(None)).group_by(Appointment.start_time).all()
        occupancy = [(row[0], row[1]) for row in occupancy if row[0]]

        # MP-16 / BR §15.  A blocked period is a *published* unavailability, so
        # the read and the write path must agree (they share
        # ``common.schedule_blocks``).  Read per **doctor**, not per schedule: a
        # block means the doctor is unavailable, whichever of their schedules the
        # caller happens to be looking at.  A row whose stored window cannot be
        # parsed covers the whole day rather than raising — the read degrades, it
        # never 500s (the F-14 rule).
        blocks = session.query(ScheduleBlock).filter(
            ScheduleBlock.organization_id == sched.organization_id,
            ScheduleBlock.doctor_id == sched.doctor_id,
            ScheduleBlock.status == "active",
            ScheduleBlock.start_date <= target,
            ScheduleBlock.end_date >= target).all()

        def _booked_between(window_start, window_end):
            return sum(count for start, count in occupancy
                       if window_start <= start < window_end)

        slots = []
        # One weekday filter, shared with the appointment write path (F-15/F-16):
        # an unusable template publishes nothing, a template for another weekday
        # publishes nothing, and a template without ``day_of_week`` still applies
        # to every day.
        blocked_slots = 0
        for t in templates_for_date(sched.slot_templates or [], target):
            maxp = t["max_patients"]
            for st, et in slot_starts(t):
                booked = _booked_between(st, et)
                reserved = 0
                if qcfg["walk_in_reserve_value"] > 0 and maxp:
                    reserved = reserved_for_capacity(maxp, org.config if org else None)
                unreserved_capacity = max(maxp - reserved, 0)
                blocked = first_covering(blocks, target, st, et) is not None
                if blocked:
                    blocked_slots += 1
                slots.append({"start_time": st, "end_time": et,
                    "max_patients": maxp, "booked": booked,
                    "reserved_walkin": reserved,
                    "unreserved_capacity": unreserved_capacity,
                    # A blocked slot is published with zero availability rather
                    # than removed: the grid must show *why* the hour is gone,
                    # and the slot boundary stays the one the write path uses.
                    "blocked": blocked,
                    "available": 0 if blocked else max(maxp - booked, 0),
                    "available_unreserved": 0 if blocked else max(unreserved_capacity - booked, 0)})
        payload["slots"] = slots
        # Which blocks removed availability, without their reason text: the
        # desk can fetch the reason from the schedule's block list, and
        # minimisation keeps free-text out of a read that only needs a label.
        payload["blocked_periods"] = [
            {"block_id": b.id,
             "start_time": b.start_time or "",
             "end_time": b.end_time or "",
             "whole_day": not (b.start_time or b.end_time),
             "window_label": window_label(b.start_time, b.end_time)}
            for b in blocks]
        payload["blocked_slot_count"] = blocked_slots
        return payload
    finally:
        session.close()