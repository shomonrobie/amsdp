"""Deterministic planner for the 90-day synthetic demo scenario — W1.2 (planning).

What this module does
---------------------
``build_plan(today, seed=..., days=...)`` returns the whole synthetic dataset as
**plain JSON-serialisable data**: organisations, branches, floors, departments,
rooms, doctors, doctor-branch assignments, schedules, sessions, patients,
appointments and the queue entries that belong to them.

It touches no database, reads no clock and writes no file.  That separation is
deliberate and is what makes the dataset testable: the *shape* of 90 days across
three tenants can be asserted in milliseconds without Postgres, and the writer
(``seed/synthetic_scenario.py``) is left with one job — insert rows in dependency
order, idempotently, through the product's own models.

Determinism contract
--------------------
* Every random draw comes from ``random.Random`` created by :func:`_rng` from
  ``(seed, purpose, ...)``.  Two builds with the same seed and the same ``today``
  produce **identical** output, and the draw for one chamber on one day cannot
  shift the draw for another — so adding a doctor changes only that doctor's rows.
* Nothing in the output depends on wall-clock time, dictionary ordering or the
  platform's time zone.  ``today`` is an argument, not a reading.
* Appointments are **only** placed on a date when the doctor has an active session
  that weekday, at a slot start the session publishes, in the chamber that session
  names.  The generator cannot produce an off-schedule booking, so the dataset
  cannot contradict the product's own availability rules.

Token numbering
---------------
Queue tokens are **not** invented here.  The plan records, for each queue entry,
the *serial* the canonical allocator must issue (``common.queue_tokens.
allocate_daily_token``) and the writer compares the allocator's answer with the
planned one, refusing to write a dataset whose numbering drifted.  The display form
therefore comes from ``token_for`` — the same function the queuing and appointment
services call — and never from string formatting in a seed script.
"""

import random
from datetime import date, datetime, time, timedelta, timezone
from zoneinfo import ZoneInfo

try:                                        # package import (from backend root)
    from seed import scenario_spec as spec
except ImportError:                         # script-mode import
    import scenario_spec as spec

from common.queue_tokens import token_for

#: Appointment statuses that mean the patient is (or was) in the queue, so the
#: appointment owns a queue entry.  ``CHECKED_IN`` is deliberately absent: at the
#: desk the token has not been issued yet, which is exactly the state the queuing
#: service moves out of when it enqueues the patient.
ENQUEUED_APPOINTMENT_STATUSES = ("IN_QUEUE", "IN_CONSULTATION", "COMPLETED")

#: Appointment status -> queue entry status where the mapping is fixed.  An
#: ``IN_QUEUE`` appointment takes its queue status from the drawn mix instead.
QUEUE_STATUS_FOR_APPOINTMENT = {
    "IN_CONSULTATION": "in_consultation",
    "COMPLETED": "completed",
}

#: The path printed into ``status_history`` for each status, starting from "no
#: status".  Every step is an edge of ``appointment.main.VALID_TRANSITIONS`` (BR
#: §18), so the appointment detail panel shows a trail the product itself would
#: have produced — not a single jump invented after the fact.
STATUS_PATH = {
    "BOOKED": ("BOOKED",),
    "AWAITING_CONFIRMATION": ("BOOKED", "AWAITING_CONFIRMATION"),
    "CONFIRMED": ("BOOKED", "CONFIRMED"),
    "CHECKED_IN": ("BOOKED", "CONFIRMED", "CHECKED_IN"),
    "IN_QUEUE": ("BOOKED", "CONFIRMED", "CHECKED_IN", "IN_QUEUE"),
    "IN_CONSULTATION": ("BOOKED", "CONFIRMED", "CHECKED_IN", "IN_QUEUE",
                        "IN_CONSULTATION"),
    "COMPLETED": ("BOOKED", "CONFIRMED", "CHECKED_IN", "IN_QUEUE",
                  "IN_CONSULTATION", "COMPLETED"),
    "CANCELLED": ("BOOKED", "CANCELLED"),
    "NO_SHOW": ("BOOKED", "CONFIRMED", "NO_SHOW"),
    "RESCHEDULED": ("BOOKED", "RESCHEDULED"),
    # Not an appointment status: the trail of a patient who checked in, waited,
    # then left.  Kept in the same table so ``_history`` has one code path, and
    # every edge is still a legal transition (``CHECKED_IN → CANCELLED``).
    "CANCELLED_AFTER_CHECKIN": ("BOOKED", "CONFIRMED", "CHECKED_IN", "CANCELLED"),
}


class PlanError(ValueError):
    """The requested plan cannot be built from the specification as written."""


# ---------------------------------------------------------------------------
# Small deterministic helpers
# ---------------------------------------------------------------------------

def _rng(seed, *parts):
    """A ``random.Random`` bound to (seed, purpose, …) — never to global state.

    ``random.Random`` accepts any hashable seed, so a string built from all the
    parts gives independent, reproducible streams: the patients' names do not
    change when the appointment counts do.
    """
    return random.Random("::".join([str(seed)] + [str(p) for p in parts]))


def _minutes(hhmm):
    """``"19:30"`` → 1170."""
    return int(hhmm[:2]) * 60 + int(hhmm[3:5])


def _hhmm(total):
    """1170 → ``"19:30"``."""
    return f"{total // 60:02d}:{total % 60:02d}"


def _slot_starts(start_time, end_time, duration):
    """Every slot start in ``[start_time, end_time)``, stepping ``duration``."""
    if duration <= 0:
        raise PlanError("slot duration must be positive")
    first, last = _minutes(start_time), _minutes(end_time)
    if last <= first:
        raise PlanError(f"shift window {start_time}-{end_time} is empty")
    return [_hhmm(m) for m in range(first, last, duration)]


def _weighted(rng, weights):
    """Pick one key of ``weights`` (a mapping key → relative weight)."""
    total = sum(weights.values())
    if total <= 0:
        raise PlanError("a status mix cannot be empty")
    pick = rng.uniform(0, total)
    running = 0.0
    for key, weight in weights.items():
        running += weight
        if pick <= running:
            return key
    return next(reversed(weights))          # float-rounding guard


def _local_to_utc_iso(day, hhmm):
    """``2026-11-28 19:05`` in the facility zone → UTC ISO timestamp.

    Stored timestamps are UTC and operational times are facility-local (BR §8), so
    history entries are converted once, here, instead of being written as naive
    local strings that later read as UTC.
    """
    zone = ZoneInfo(spec.FACILITY_TZ)
    local = datetime.combine(day, time(int(hhmm[:2]), int(hhmm[3:5])), tzinfo=zone)
    return local.astimezone(timezone.utc).isoformat()


def window(today, days=None, past_days=None):
    """The inclusive ``(start, end)`` date window anchored on ``today``.

    ``past_days`` of history, ``today`` itself, then the remainder as future
    bookings.  Raises :class:`PlanError` rather than silently clipping when the
    anchor falls outside the window it was asked for.
    """
    days = spec.DEFAULT_DAYS if days is None else int(days)
    past_days = spec.PAST_DAYS if past_days is None else int(past_days)
    if days < 1:
        raise PlanError("the scenario window needs at least one day")
    if past_days < 0 or past_days >= days:
        raise PlanError(
            f"past_days={past_days} must be >= 0 and < days={days}, or the anchor "
            "day would fall outside the window")
    start = today - timedelta(days=past_days)
    end = start + timedelta(days=days - 1)
    return start, end


def _phase(day, today):
    """``past`` / ``today`` / ``future`` — which status mix this day uses."""
    if day < today:
        return "past"
    if day == today:
        return "today"
    return "future"


def _status_mix(phase):
    return {
        "past": spec.STATUS_MIX_PAST,
        "today": spec.STATUS_MIX_TODAY,
        "future": spec.STATUS_MIX_FUTURE,
    }[phase]


def _history(day, start_time, status, *, actor):
    """A ``status_history`` chain for ``status`` with facility-local→UTC stamps.

    Each step is placed a few minutes apart before the slot start, so the trail is
    ordered and plausible (booked earliest, completed last) without pretending to
    know the real minute a receptionist clicked.
    """
    path = STATUS_PATH[status]
    base = _minutes(start_time) - (10 * len(path))
    entries = []
    previous = ""
    for index, step in enumerate(path):
        stamp = _hhmm(max(0, min(23 * 60 + 59, base + index * 10)))
        entries.append({"from": previous, "to": step, "actor": actor,
                        "at": _local_to_utc_iso(day, stamp)})
        previous = step
    return entries


# ---------------------------------------------------------------------------
# Reference rows: tenants, facility structure and doctors
# ---------------------------------------------------------------------------

def _index(rows, key="id"):
    """``{row[key]: row}`` — with a duplicate-key guard the spec cannot dodge."""
    indexed = {}
    for row in rows:
        value = row[key]
        if value in indexed:
            raise PlanError(f"duplicate {key} in the scenario specification: {value}")
        indexed[value] = row
    return indexed


def _reference_rows():
    """Resolve the specification into rows with every foreign key filled in.

    Everything the model requires is derived here once — a room's
    ``organization_id`` from its branch, a session's chamber from the doctor's
    ``branch_rooms`` — so a typo in the specification fails immediately with a
    named error instead of surfacing as a foreign-key violation 2 000 rows into a
    write.
    """
    organizations = [dict(row) for row in spec.ORGANIZATIONS]
    org_by_id = _index(organizations)

    branches = []
    for row in spec.BRANCHES:
        branch = dict(row)
        if branch["organization_id"] not in org_by_id:
            raise PlanError(f"branch {branch['id']} names unknown organization "
                            f"{branch['organization_id']}")
        branches.append(branch)
    branch_by_id = _index(branches)

    def _scoped(rows, kind):
        resolved = []
        for row in rows:
            item = dict(row)
            branch = branch_by_id.get(item["branch_id"])
            if branch is None:
                raise PlanError(f"{kind} {item['id']} names unknown branch "
                                f"{item['branch_id']}")
            item["organization_id"] = branch["organization_id"]
            resolved.append(item)
        _index(resolved)
        return resolved

    floors = _scoped(spec.FLOORS, "floor")
    departments = _scoped(spec.DEPARTMENTS, "department")
    rooms = _scoped(spec.ROOMS, "room")

    floor_by_id = _index(floors)
    department_by_id = _index(departments)
    room_by_id = _index(rooms)

    for room in rooms:
        floor_id = room.get("floor_id")
        if floor_id and floor_id not in floor_by_id:
            raise PlanError(f"room {room['id']} names unknown floor {floor_id}")
        department_id = room.get("department_id")
        if department_id and department_id not in department_by_id:
            raise PlanError(f"room {room['id']} names unknown department "
                            f"{department_id}")
        if floor_id and floor_by_id[floor_id]["branch_id"] != room["branch_id"]:
            raise PlanError(f"room {room['id']} sits on a floor of another branch")

    doctors = []
    doctor_branches = []
    for row in spec.DOCTORS:
        doctor = {
            "id": row["id"],
            "organization_id": row["organization_id"],
            "name": row["name"],
            "mobile": row["mobile"],
            "speciality": row["speciality"],
            "qualification": row["qualification"],
            "registration_number": row["registration_number"],
            "bmdc_verification_status": row["bmdc_verification_status"],
            "consultation_fee": row["consultation_fee"],
            "locale": row["locale"],
            "status": "active",
        }
        if doctor["organization_id"] not in org_by_id:
            raise PlanError(f"doctor {doctor['id']} names unknown organization")
        branch_rooms = row["branch_rooms"]
        primary = row["primary_branch_id"]
        if primary not in branch_rooms:
            raise PlanError(f"doctor {row['id']} has primary branch {primary} "
                            "without a chamber there")
        for branch_id, room_id in branch_rooms.items():
            branch = branch_by_id.get(branch_id)
            if branch is None:
                raise PlanError(f"doctor {row['id']} works at unknown branch "
                                f"{branch_id}")
            if branch["organization_id"] != doctor["organization_id"]:
                raise PlanError(f"doctor {row['id']} would work across tenants "
                                f"(branch {branch_id})")
            room = room_by_id.get(room_id)
            if room is None:
                raise PlanError(f"doctor {row['id']} names unknown room {room_id}")
            if room["branch_id"] != branch_id:
                raise PlanError(f"doctor {row['id']}'s room {room_id} is not in "
                                f"branch {branch_id}")
            doctor_branches.append({
                "id": f"scn-db-{row['id'][4:]}-{branch_id[4:]}",
                "doctor_id": row["id"],
                "branch_id": branch_id,
                "room_id": room_id,
                "is_primary": branch_id == primary,
                "status": "active",
            })
        doctors.append(doctor)

    _index(doctor_branches)

    return {
        "organizations": organizations,
        "branches": branches,
        "floors": floors,
        "departments": departments,
        "rooms": rooms,
        "doctors": doctors,
        "doctor_branches": doctor_branches,
        "index": {
            "organization": org_by_id,
            "branch": branch_by_id,
            "floor": floor_by_id,
            "department": department_by_id,
            "room": room_by_id,
            "doctor": _index(doctors),
        },
    }


# ---------------------------------------------------------------------------
# Synthetic patients
# ---------------------------------------------------------------------------

def _patients(seed):
    """The organisation-local synthetic patient register.

    Names are composed from the fictional pools in the specification by *index*,
    not by draw, so the 60 names in an organisation are guaranteed unique (three
    surnames per first name, twenty first names) while address, age and sex still
    vary.  Mobiles are the reserved synthetic block and unique across the whole
    dataset; no date of birth and no national id is fabricated.
    """
    patients = []
    for org_index, org in enumerate(spec.ORGANIZATIONS):
        rng = _rng(seed, "patients", org["id"])
        areas = spec.ADDRESS_AREAS[org["id"]]
        org_serial = (org_index + 1) * 1000
        for i in range(spec.PATIENTS_PER_ORG):
            male = i % 2 == 0
            pool = spec.MALE_FIRST_NAMES if male else spec.FEMALE_FIRST_NAMES
            first = pool[i % len(pool)]
            last = spec.LAST_NAMES[(i // len(pool) + i) % len(spec.LAST_NAMES)]
            area = areas[rng.randrange(len(areas))]
            street = spec.ADDRESS_STREETS[rng.randrange(len(spec.ADDRESS_STREETS))]
            patients.append({
                "id": f"scn-pat-{org['id'][-3:]}-{i + 1:03d}",
                "organization_id": org["id"],
                "name": f"{first} {last}",
                "mobile": f"{spec.SYNTHETIC_MOBILE_PREFIX}{org_serial + i + 1:05d}",
                "sex": "male" if male else "female",
                "age": rng.randint(*spec.PATIENT_AGE_RANGE),
                "address": (f"House {rng.randint(1, 99)}, {street}, {area} — "
                            f"{spec.SYNTHETIC_ADDRESS_MARKER}"),
            })
    return patients


# ---------------------------------------------------------------------------
# Schedules and weekly sessions
# ---------------------------------------------------------------------------

def _schedules_and_sessions(reference, start, end):
    """One ``Schedule`` per (doctor, branch) and one session per weekday.

    The chamber comes from the doctor's assignment at that branch and the shift
    catalogue supplies the window, slot length and seats per slot.  The two
    collisions the database would refuse are refused here first, by name:

    * ``(room, weekday, start)`` — one active session per chamber per weekday start;
    * ``(doctor, weekday, start)`` — one active session per doctor per weekday start.
    """
    index = reference["index"]
    assignment_by_pair = {(row["doctor_id"], row["branch_id"]): row
                          for row in reference["doctor_branches"]}
    schedules = {}
    sessions = []
    shift_by_session = {}
    seen_room = {}
    seen_doctor = {}

    for row in spec.SESSIONS:
        doctor = index["doctor"].get(row["doctor_id"])
        if doctor is None:
            raise PlanError(f"session names unknown doctor {row['doctor_id']}")
        branch_id = row["branch_id"]
        assignment = assignment_by_pair.get((doctor["id"], branch_id))
        if assignment is None:
            raise PlanError(f"doctor {doctor['id']} has a session at branch "
                            f"{branch_id} they are not assigned to")
        room = index["room"][assignment["room_id"]]
        shift_name = row["shift"]
        shift = spec.SHIFTS.get(shift_name)
        if shift is None:
            raise PlanError(f"session for {doctor['id']} names unknown shift "
                            f"{shift_name}")
        minutes = spec.SHIFT_SLOT_MINUTES[shift_name]
        max_patients = spec.SHIFT_MAX_PATIENTS[shift_name]

        schedule_id = f"scn-sch-{doctor['id'][7:]}-{branch_id[4:]}"
        schedule = schedules.setdefault(schedule_id, {
            "id": schedule_id,
            "doctor_id": doctor["id"],
            "organization_id": doctor["organization_id"],
            "branch_id": branch_id,
            "appointment_model": "time_slot",
            "effective_from": start.isoformat(),
            "effective_to": end.isoformat(),
            "slot_templates": [],
            "status": "active",
        })

        for day in row["days"]:
            if not 0 <= day <= 6:
                raise PlanError(f"session for {doctor['id']} names weekday {day}")
            room_key = (room["id"], day, shift["start_time"])
            if room_key in seen_room:
                raise PlanError(f"chamber {room['id']} would hold two sessions "
                                f"starting {shift['start_time']} on weekday {day}")
            doctor_key = (doctor["id"], day, shift["start_time"])
            if doctor_key in seen_doctor:
                raise PlanError(f"doctor {doctor['id']} would hold two sessions "
                                f"starting {shift['start_time']} on weekday {day}")
            seen_room[room_key] = True
            seen_doctor[doctor_key] = True

            session_id = (f"scn-ses-{doctor['id'][7:]}-{branch_id[4:]}-{day}-"
                          f"{shift['start_time'].replace(':', '')}")
            sessions.append({
                "id": session_id,
                "organization_id": doctor["organization_id"],
                "branch_id": branch_id,
                "schedule_id": schedule_id,
                "doctor_id": doctor["id"],
                "day_of_week": day,
                "start_time": shift["start_time"],
                "end_time": shift["end_time"],
                "floor_id": room.get("floor_id"),
                "department_id": room.get("department_id"),
                "room_id": room["id"],
                "slot_duration_minutes": minutes,
                "max_patients": max_patients,
                "effective_from": start.isoformat(),
                "effective_to": end.isoformat(),
                "status": "active",
            })
            shift_by_session[session_id] = shift_name
            schedule["slot_templates"].append({
                "day_of_week": day,
                "start_time": shift["start_time"],
                "end_time": shift["end_time"],
                "slot_duration_minutes": minutes,
                "max_patients": max_patients,
            })

    for schedule in schedules.values():
        schedule["slot_templates"].sort(key=lambda t: (t["day_of_week"],
                                                       t["start_time"]))
    sessions.sort(key=lambda s: (s["day_of_week"], s["start_time"], s["doctor_id"]))
    return list(schedules.values()), sessions, shift_by_session


# ---------------------------------------------------------------------------
# Appointment candidates
# ---------------------------------------------------------------------------

def _dates(start, end):
    """Every date in ``[start, end]`` inclusive."""
    day = start
    while day <= end:
        yield day
        day += timedelta(days=1)


def _candidate_slots(sessions, start, end, seed, shift_by_session):
    """Where patients *could* sit, before any status is assigned.

    For every session on every matching weekday the planner draws an occupancy
    (from the shift's range) and then seats that many patients in distinct slot
    windows, never exceeding a window's ``max_patients``.  The result is a flat
    list of candidate visits; whether each one is cancelled, completed or merely
    booked is decided later, per organisation-day, so the cancellation quota can be
    exact.
    """
    candidates = []
    for session in sessions:
        slot_length = session["slot_duration_minutes"]
        max_patients = session["max_patients"]
        shift = spec.SHIFTS[shift_by_session[session["id"]]]
        slots = _slot_starts(session["start_time"], session["end_time"], slot_length)
        seats = len(slots) * max_patients
        for day in _dates(start, end):
            if day.weekday() != session["day_of_week"]:
                continue
            rng = _rng(seed, "occupancy", session["id"], day.isoformat())
            if rng.random() < spec.EMPTY_SESSION_RATE:
                continue
            target = max(1, int(round(seats * rng.uniform(*shift["fill"]))))
            order = list(slots)
            rng.shuffle(order)
            times = []
            for slot in order:
                if len(times) >= target:
                    break
                take = rng.randint(1, max_patients)
                times.extend([slot] * min(take, target - len(times)))
            times.sort()
            for start_time in times:
                candidates.append({
                    "organization_id": session["organization_id"],
                    "branch_id": session["branch_id"],
                    "doctor_id": session["doctor_id"],
                    "session_id": session["id"],
                    "schedule_id": session["schedule_id"],
                    "room_id": session["room_id"],
                    "floor_id": session["floor_id"],
                    "department_id": session["department_id"],
                    "date": day,
                    "start_time": start_time,
                    "shift": shift_by_session[session["id"]],
                })
    return candidates


def _assign_statuses(candidates, today, seed):
    """Assign an appointment status to every candidate, with an exact daily quota.

    The cancellation target is applied as a *count* per organisation-day —
    ``round(n × 0.25)`` — and the victims are chosen by a draw seeded on that
    organisation and date.  A per-appointment coin flip would only satisfy 20–30 %
    on average over thousands of rows; this satisfies it on every single day, which
    is what makes the realised rate reportable and stable across seeds.

    On the anchor day a deterministic share of the cancellations are marked as
    having happened *after* check-in, which is what gives the queue a
    ``cancelled`` entry to demonstrate.
    """
    groups = {}
    for candidate in candidates:
        groups.setdefault((candidate["organization_id"], candidate["date"]),
                          []).append(candidate)

    for (org_id, day) in sorted(groups):
        group = groups[(org_id, day)]
        rng = _rng(seed, "statuses", org_id, day.isoformat())
        quota = int(round(len(group) * spec.CANCELLATION_TARGET))
        cancelled = set(rng.sample(range(len(group)), quota)) if quota else set()
        mix = _status_mix(_phase(day, today))
        for index, candidate in enumerate(group):
            if index in cancelled:
                candidate["status"] = "CANCELLED"
            else:
                candidate["status"] = _weighted(rng, mix)

        if day == today:
            _guarantee_today_states(group)
            after_checkin = [c for c in group if c["status"] == "CANCELLED"]
            quota_after = int(round(len(after_checkin)
                                    * spec.CANCELLED_AFTER_CHECKIN_RATE))
            # At least one, when the day has a cancellation at all: the programme
            # asks the demo to show the ``cancelled`` queue state, and a rounded
            # 20 % of three cancellations is zero.
            if after_checkin:
                quota_after = max(1, quota_after)
                for candidate in rng.sample(after_checkin, quota_after):
                    candidate["cancel_after_checkin"] = True
    return groups


#: Appointment states the anchor day must contain for the demo to be able to show
#: the full lifecycle, whatever the weighted draw produced.
_ANCHOR_STATES = ("IN_QUEUE", "IN_CONSULTATION", "COMPLETED")


def _guarantee_today_states(group):
    """Force the anchor day to contain the states the demonstration needs.

    A weighted draw over ten appointments will usually contain all of them and
    occasionally not — and "occasionally not" is exactly how a demo breaks.  Any
    missing state is assigned to the first appointment still sitting on a
    non-terminal status (``BOOKED``/``CONFIRMED``/...), which is a status it could
    legitimately have reached, so the row stays coherent; the history is rebuilt
    from the final status anyway.
    """
    present = {candidate["status"] for candidate in group}
    for wanted in _ANCHOR_STATES:
        if wanted in present:
            continue
        for candidate in group:
            if candidate["status"] in ("CANCELLED", "NO_SHOW", "RESCHEDULED"):
                continue
            if candidate["status"] == wanted or candidate["status"] in _ANCHOR_STATES:
                continue
            candidate["status"] = wanted
            present.add(wanted)
            break


# ---------------------------------------------------------------------------
# Appointments
# ---------------------------------------------------------------------------

def _appointments(groups, reference, patients, seed):
    """Materialise the appointment rows from the statused candidates.

    Returns ``(appointments, cancelled_after_checkin)`` — the second value is the
    set of appointment ids whose cancellation happened after check-in, which the
    queue builder turns into ``cancelled`` queue entries.
    """
    index = reference["index"]
    patients_by_org = {}
    for patient in patients:
        patients_by_org.setdefault(patient["organization_id"], []).append(patient)

    appointments = []
    cancelled_after_checkin = set()

    for key in sorted(groups):
        org_id, day = key
        group = sorted(groups[key], key=lambda c: (c["doctor_id"], c["start_time"]))
        pool = patients_by_org[org_id]
        rng = _rng(seed, "who", org_id, day.isoformat())
        if len(group) <= len(pool):
            chosen = rng.sample(pool, len(group))
        else:                       # a very busy day reuses patients, as reality does
            chosen = [rng.choice(pool) for _ in group]

        serial_by_doctor = {}
        for candidate, patient in zip(group, chosen):
            doctor_id = candidate["doctor_id"]
            serial = serial_by_doctor.get(doctor_id, 0) + 1
            serial_by_doctor[doctor_id] = serial
            room = index["room"][candidate["room_id"]]
            floor = index["floor"].get(candidate["floor_id"]) or {}
            department = index["department"].get(candidate["department_id"]) or {}
            status = candidate["status"]
            history_key = ("CANCELLED_AFTER_CHECKIN"
                           if candidate.get("cancel_after_checkin") else status)
            appointment_id = (f"scn-appt-{day.isoformat()}-{doctor_id[7:]}"
                              f"-{serial:02d}")
            if candidate.get("cancel_after_checkin"):
                cancelled_after_checkin.add(appointment_id)
            appointments.append({
                "id": appointment_id,
                "organization_id": org_id,
                "branch_id": candidate["branch_id"],
                "patient_id": patient["id"],
                "doctor_id": doctor_id,
                "appointment_date": day.isoformat(),
                "start_time": candidate["start_time"],
                "serial_number": serial,
                "appointment_type": "scheduled",
                "booking_source": spec.BOOKING_SOURCE_BY_STATUS.get(
                    status, "reception"),
                "status": status,
                "status_history": _history(day, candidate["start_time"],
                                           history_key, actor=spec.SEED_MARKER),
                # Issued at check-in by the writer, through the canonical
                # allocator — never formatted here.
                "token_number": None,
                "notes": "",
                "session_id": candidate["session_id"],
                "schedule_id": candidate["schedule_id"],
                "floor_id": candidate["floor_id"],
                "floor_name": floor.get("name"),
                "department_id": candidate["department_id"],
                "department_name": department.get("name"),
                "room_id": room["id"],
                "room_name": room["name"],
                "created_by": spec.SEED_MARKER,
            })
    return appointments, cancelled_after_checkin


# ---------------------------------------------------------------------------
# Queue entries
# ---------------------------------------------------------------------------
#: Sort key that puts walk-ins after every booked patient of the day.
_LAST = "99:99"


def _queue_entries(appointments, cancelled_after_checkin, reference, patients,
                   today, seed):
    """Queue entries: the anchor day's live queue, its recent history, walk-ins.

    Three sources, all honest about the state they represent:

    * an ``IN_QUEUE``/``IN_CONSULTATION``/``COMPLETED`` appointment on the anchor
      day owns a queue entry — an ``IN_QUEUE`` one draws its queue status from the
      mix (waiting / called / skipped), the other two map to
      ``in_consultation``/``completed``, because a patient cannot be in the chair,
      or finished, without having been in the queue;
    * completed visits on the previous :data:`QUEUE_HISTORY_DAYS` days get
      ``completed`` entries, so the queue reports are not empty on day one;
    * walk-ins are enqueued without an appointment (BR §25), appended after the
      booked patients of the doctor they were sent to.

    ``position`` and ``serial`` are the same number, because this dataset never
    re-inserts a patient: the token a patient received at the desk is the token
    they keep.  ``expected_token`` is :func:`token_for`'s answer for that serial —
    the writer compares the allocator's return value with it and refuses to write a
    dataset whose numbering drifted; it is never trusted as the source of truth.
    """
    today_iso = today.isoformat()
    pending = []

    for appointment in appointments:
        status = appointment["status"]
        day = appointment["appointment_date"]
        shared = {
            "organization_id": appointment["organization_id"],
            "branch_id": appointment["branch_id"],
            "doctor_id": appointment["doctor_id"],
            "date": day,
            "patient_id": appointment["patient_id"],
            "appointment_id": appointment["id"],
            "entry_source": "appointment",
            "start_time": appointment["start_time"],
        }
        if day == today_iso:
            if appointment["id"] in cancelled_after_checkin:
                pending.append(dict(shared, kind="cancelled"))
            elif status in ENQUEUED_APPOINTMENT_STATUSES:
                # The queue state follows the appointment: a finished visit is a
                # ``completed`` entry, not a drawn one.  Only ``IN_QUEUE`` takes a
                # status from the mix, because "waiting / called / skipped" are the
                # states a patient who is still waiting can be in.
                kind = {"IN_QUEUE": "live",
                        "IN_CONSULTATION": "in_consultation",
                        "COMPLETED": "completed"}[status]
                pending.append(dict(shared, kind=kind))
        elif (status == "COMPLETED"
              and (today - date.fromisoformat(day)).days <= spec.QUEUE_HISTORY_DAYS):
            pending.append(dict(shared, kind="completed"))

    pending.extend(_walk_ins(appointments, patients, today, seed))

    grouped = {}
    for item in pending:
        grouped.setdefault((item["doctor_id"], item["date"]), []).append(item)

    entries = []
    for (doctor_id, day) in sorted(grouped):
        rows = sorted(grouped[(doctor_id, day)],
                      key=lambda r: (r["start_time"], str(r["patient_id"])))
        rng = _rng(seed, "queue", doctor_id, day)
        for position, item in enumerate(rows, start=1):
            kind = item["kind"]
            status = (_weighted(rng, spec.QUEUE_STATUS_MIX_TODAY)
                      if kind in ("live", "walk_in") else kind)
            stamp = _local_to_utc_iso(
                date.fromisoformat(day),
                "08:00" if item["start_time"] == _LAST else item["start_time"])
            entries.append({
                "id": f"scn-qe-{doctor_id[7:]}-{day}-{position:02d}",
                "organization_id": item["organization_id"],
                "branch_id": item["branch_id"],
                "doctor_id": doctor_id,
                "date": day,
                "position": position,
                "serial": position,
                "expected_token": token_for(doctor_id, position),
                "patient_id": item["patient_id"],
                "appointment_id": item["appointment_id"],
                "entry_source": item["entry_source"],
                "status": status,
                "status_history": [{"from": "", "to": status,
                                    "actor": spec.SEED_MARKER, "at": stamp}],
                "position_history": [{"position": position,
                                      "actor": spec.SEED_MARKER, "at": stamp}],
                "notes": "",
                "added_by": spec.SEED_MARKER,
            })

    _guarantee_queue_states(entries, today_iso)
    return entries


def _walk_ins(appointments, patients, today, seed):
    """Walk-in queue entries on the anchor day, for doctors who are in session."""
    today_iso = today.isoformat()
    today_appointments = [a for a in appointments
                          if a["appointment_date"] == today_iso]
    if not today_appointments:
        return []
    # The doctors the front desk actually sends walk-ins to: those with the most
    # patients already on the board today, which is what a real queue looks like.
    load = {}
    for appointment in today_appointments:
        load[appointment["doctor_id"]] = load.get(appointment["doctor_id"], 0) + 1
    busiest = sorted(load, key=lambda doctor: (-load[doctor], doctor))
    rng = _rng(seed, "walk-ins", today_iso)
    by_org = {}
    for patient in patients:
        by_org.setdefault(patient["organization_id"], []).append(patient)

    items = []
    for index in range(spec.WALK_IN_COUNT_TODAY):
        doctor_id = busiest[index % len(busiest)]
        anchor = next(a for a in today_appointments if a["doctor_id"] == doctor_id)
        pool = by_org[anchor["organization_id"]]
        patient = pool[rng.randrange(len(pool))]
        items.append({
            "organization_id": anchor["organization_id"],
            "branch_id": anchor["branch_id"],
            "doctor_id": doctor_id,
            "date": today_iso,
            "patient_id": patient["id"],
            "appointment_id": None,
            "entry_source": "walk_in",
            "start_time": _LAST,
            "kind": "walk_in",
        })
    return items


def _guarantee_queue_states(entries, today_iso):
    """Make sure the anchor day shows waiting, called and skipped at least once.

    The programme requires the demo to *demonstrate* those states, and a 55/25/20 draw
    over a handful of live entries will sometimes omit one.  Conversion happens only
    inside the set of states an ``IN_QUEUE`` appointment can legitimately hold, so no
    appointment status is contradicted — and it only ever takes an entry from a state
    that still has **more than one**, so filling one gap cannot open another.
    """
    drawable = ("waiting", "called", "skipped")
    today_entries = [e for e in entries if e["date"] == today_iso]
    counts = {}
    for entry in today_entries:
        counts[entry["status"]] = counts.get(entry["status"], 0) + 1

    for wanted in spec.QUEUE_STATES_REQUIRED_TODAY:
        if wanted not in drawable:
            continue                      # guaranteed by the status mapping
        if counts.get(wanted):
            continue
        donor = next((state for state in drawable if counts.get(state, 0) > 1), None)
        if donor is None:
            continue                      # nothing to spare; the validator will say so
        for entry in today_entries:
            if entry["status"] == donor:
                entry["status"] = wanted
                entry["status_history"] = [
                    {"from": "", "to": wanted, "actor": spec.SEED_MARKER,
                     "at": entry["status_history"][0]["at"]}]
                counts[donor] -= 1
                counts[wanted] = counts.get(wanted, 0) + 1
                break


# ---------------------------------------------------------------------------
# Public vocabulary mirrors (equality with the services is asserted by the tests)
# ---------------------------------------------------------------------------
# The planner deliberately does not import a FastAPI service module: it has to run
# without an application, an engine or a settings file.  These two tuples therefore
# *mirror* the vocabularies, and ``tests/test_synthetic_scenario_plan.py`` asserts
# that the mirror equals ``appointment.main.VALID_TRANSITIONS`` and
# ``queuing.main._TRANSITIONS`` — so drift is a red test, not a silent dataset.
APPOINTMENT_STATUSES = (
    "BOOKED", "AWAITING_CONFIRMATION", "CONFIRMED", "CHECKED_IN", "IN_QUEUE",
    "IN_CONSULTATION", "CANCELLED", "NO_SHOW", "COMPLETED", "RESCHEDULED",
)

QUEUE_STATUSES = (
    "waiting", "called", "in_consultation", "skipped", "completed", "cancelled",
    "no_show",
)


def queue_token(entry):
    """The display token the canonical allocator must issue for a plan entry."""
    return token_for(entry["doctor_id"], entry["serial"])


def shift_of(hhmm):
    """Which shift a slot start belongs to (``"other"`` when it is in none)."""
    minute = _minutes(hhmm)
    for name, shift in spec.SHIFTS.items():
        if _minutes(shift["start_time"]) <= minute < _minutes(shift["end_time"]):
            return name
    return "other"


# ---------------------------------------------------------------------------
# Synthetic staff accounts and queue displays (W1.1 close-out, W1.3)
# ---------------------------------------------------------------------------

def _suffix(identifier):
    """The trailing segment of a synthetic id (``scn-br-111`` → ``111``)."""
    return identifier.rsplit("-", 1)[-1]


def _staff_accounts(reference):
    """One account per role per scope, derived from the reference tree.

    The shape is deliberately *organisational*, not decorative:

    * every organization gets exactly one ``org_admin`` with **no** branch — the
      organization-wide role the product defines (``common.permissions``);
    * every branch gets a ``branch_admin``, a ``receptionist`` and an
      ``assistant``, each carrying that branch id, because a branch-scoped role
      with no branch can reach nothing (and would fail closed at every route);
    * every doctor gets an account linked to ``doctor_id`` *and* an explicit
      ``staff_doctor_assignments`` row — ``common.auth`` refuses the legacy
      column once that table exists, so an account without an assignment would
      see no queue at all;
    * every assistant is assigned to one doctor of its branch, which is what
      ``can_access_doctor`` checks.

    Nothing here carries a credential: see the module comment in
    ``scenario_spec``.  ``common.permissions`` decides what each role may do;
    this function only decides which *scope* the role is instantiated in.
    """
    organizations = reference["organizations"]
    branches = reference["branches"]
    doctors = reference["doctors"]

    users, assignments = [], []

    def _add(user, doctor_id=None):
        users.append(user)
        if doctor_id:
            assignments.append({
                "id": f"scn-sda-{user['id'].split('scn-usr-', 1)[1]}",
                "staff_user_id": user["id"],
                "doctor_id": doctor_id,
                "organization_id": user["organization_id"],
                "status": "active",
            })

    primary_branch = {row["doctor_id"]: row["branch_id"]
                      for row in reference["doctor_branches"] if row["is_primary"]}
    doctors_by_branch = {}
    for doctor in sorted(doctors, key=lambda row: row["id"]):
        branch_id = primary_branch.get(doctor["id"])
        if branch_id:
            doctors_by_branch.setdefault(branch_id, []).append(doctor["id"])

    def _account(identifier, username, organization_id, branch_id, doctor_id,
                 display_name, role, locale):
        return {
            "id": f"scn-usr-{identifier}",
            "organization_id": organization_id,
            "branch_id": branch_id,
            "doctor_id": doctor_id,
            "username": username,
            "display_name": display_name,
            "role": role,
            "email": f"{username}@{spec.SYNTHETIC_EMAIL_DOMAIN}",
            "locale": locale,
            "status": "active",
        }

    for org in organizations:
        org_suffix = _suffix(org["id"])
        _add(_account(f"{org_suffix}-orgadmin", f"scn-{org_suffix}-orgadmin",
                      org["id"], None, None,
                      f"Org Admin (Synthetic {org_suffix})", "org_admin",
                      org["locale"]))

        for branch in [row for row in branches if row["organization_id"] == org["id"]]:
            branch_suffix = _suffix(branch["id"])
            for role, tag in (("branch_admin", "bradmin"),
                              ("receptionist", "recep"),
                              ("assistant", "assist")):
                doctor_id = None
                if role == "assistant":
                    candidates = doctors_by_branch.get(branch["id"]) or []
                    if not candidates:
                        raise PlanError(
                            f"branch {branch['id']} has no doctor, so an assistant "
                            "account there could reach no queue")
                    doctor_id = candidates[0]
                _add(_account(f"{branch_suffix}-{tag}", f"scn-{branch_suffix}-{tag}",
                              org["id"], branch["id"], doctor_id,
                              f"{role.replace('_', ' ').title()} "
                              f"(Synthetic {branch_suffix})", role,
                              spec.STAFF_ROLE_LOCALE.get(role) or "en"),
                     doctor_id=doctor_id)

    for doctor in doctors:
        doctor_suffix = _suffix(doctor["id"])
        _add(_account(f"doc-{doctor_suffix}", f"scn-doc-{doctor_suffix}",
                      doctor["organization_id"],
                      primary_branch.get(doctor["id"]), doctor["id"],
                      f"{doctor['name']} — account", "doctor", doctor["locale"]),
             doctor_id=doctor["id"])

    return users, assignments


def _queue_displays(reference, staff_users):
    """Four public boards per organization: every scope type, both languages.

    The programme's W1.1 item asks for **more than one display scope/language**,
    and MD-12/MD-17 make scope, language and published fields per-display
    settings.  A dataset with a single board cannot show that, so each
    organization publishes:

    ``branch``      the whole branch, Bangla   — the historic board
    ``department``  one department, English    — a departmental screen
    ``doctors``     two named doctors, Bangla  — a chamber-group screen
    ``room``        one chamber, English       — a door-side screen

    ``created_by`` is the organization's own ``org_admin``, because that is who
    would create a board in the product — and it proves the staff rows written in
    the same run are addressable by a foreign key.
    """
    displays, memberships = [], []
    branches = reference["branches"]
    rooms = reference["rooms"]
    departments = {row["id"] for row in reference["departments"]}
    assignments = reference["doctor_branches"]
    admin_by_org = {row["organization_id"]: row["id"] for row in staff_users
                    if row["role"] == "org_admin"}

    for org in reference["organizations"]:
        org_branches = sorted(
            (row for row in branches if row["organization_id"] == org["id"]),
            key=lambda row: row["id"])
        if not org_branches:
            raise PlanError(f"organization {org['id']} has no branch to display")
        main = org_branches[0]
        second = org_branches[-1]

        branch_rooms = sorted((row for row in rooms
                               if row["branch_id"] == main["id"]),
                              key=lambda row: row["id"])
        department_id = next((row["department_id"] for row in branch_rooms
                              if row.get("department_id")), None)
        if department_id is None or department_id not in departments:
            raise PlanError(f"branch {main['id']} has no departmented room, so the "
                            "department scope cannot be demonstrated")
        at_second = sorted((item for item in assignments
                            if item["branch_id"] == second["id"]),
                           key=lambda item: item["id"])
        room_id = next((item["room_id"] for item in at_second), None)
        if room_id is None:
            raise PlanError(f"branch {second['id']} has no doctor chamber, so the "
                            "room scope cannot be demonstrated")
        at_main = sorted((item for item in assignments
                          if item["branch_id"] == main["id"]),
                         key=lambda item: item["id"])
        membership = [item["doctor_id"] for item in at_main][:2]
        if not membership:
            raise PlanError(f"branch {main['id']} has no doctor, so the doctors "
                            "scope cannot be demonstrated")

        boards = (
            (main, "hall", "branch", "bn", None, None,
             f"{main['code']} — Branch Board (Synthetic)"),
            (main, "dept", "department", "en", department_id, None,
             f"{main['code']} — Department Board (Synthetic)"),
            (main, "docs", "doctors", "bn", None, None,
             f"{main['code']} — Doctor Board (Synthetic)"),
            (second, "room", "room", "en", None, room_id,
             f"{second['code']} — Chamber Board (Synthetic)"),
        )
        for branch, kind, scope_type, language, dept, room, name in boards:
            display_id = f"scn-dsp-{_suffix(branch['id'])}-{kind}"
            displays.append({
                "id": display_id,
                "organization_id": org["id"],
                "branch_id": branch["id"],
                "name": name,
                "code": f"{_suffix(branch['id'])}-{kind}",
                "language": language,
                "scope_type": scope_type,
                "department_id": dept,
                "room_id": room,
                "footer_text": spec.DISPLAY_FOOTERS[language],
                "show_room": scope_type != "room",
                "show_estimated_wait": scope_type != "room",
                "show_waiting_count": True,
                "status": "active",
                "created_by": admin_by_org.get(org["id"]),
            })
            if scope_type == "doctors":
                memberships.extend({"display_id": display_id,
                                    "doctor_id": doctor_id}
                                   for doctor_id in membership)
    return displays, memberships


# ---------------------------------------------------------------------------
# The plan
# ---------------------------------------------------------------------------

def build_plan(today, seed=None, days=None, past_days=None):
    """Build the complete synthetic dataset for the window anchored on ``today``.

    written anywhere and nothing is read from anywhere.  Call :func:`validate_plan`
    — or use the CLI, which does — before writing the result into a database.

    ``past_days`` defaults to :data:`scenario_spec.PAST_DAYS`.  A window shorter
    than that (a fast integration test) centres its anchor instead of refusing,
    because "45 days of history" is a property of the 90-day deliverable, not of
    every plan that happens to be built.
    """
    if isinstance(today, datetime):
        today = today.date()
    if not isinstance(today, date):
        raise PlanError("today must be a datetime.date (the anchor of the window)")
    seed = spec.DEFAULT_SEED if seed is None else seed
    days = spec.DEFAULT_DAYS if days is None else int(days)
    if past_days is None:
        past_days = spec.PAST_DAYS if days > spec.PAST_DAYS else days // 2
    start, end = window(today, days, past_days)

    reference = _reference_rows()
    # W1.1 close-out / W1.3: the tenant-scoped staff accounts and the public
    # display configuration belong to the same plan, so `--plan` reports them and
    # `--apply` writes them inside the same single transaction.
    staff_users, staff_doctor_assignments = _staff_accounts(reference)
    queue_displays, queue_display_doctors = _queue_displays(reference, staff_users)
    patients = _patients(seed)
    schedules, sessions, shift_by_session = _schedules_and_sessions(
        reference, start, end)
    candidates = _candidate_slots(sessions, start, end, seed, shift_by_session)
    groups = _assign_statuses(candidates, today, seed)
    appointments, cancelled_after_checkin = _appointments(
        groups, reference, patients, seed)
    queue_entries = _queue_entries(appointments, cancelled_after_checkin,
                                   reference, patients, today, seed)

    return {
        "meta": {
            "scenario_id": spec.SCENARIO_ID,
            "scenario_version": spec.SCENARIO_VERSION,
            "seed": seed,
            "days": (end - start).days + 1,
            "anchor_date": today.isoformat(),
            "start_date": start.isoformat(),
            "end_date": end.isoformat(),
            "timezone": spec.FACILITY_TZ,
            "created_by_marker": spec.SEED_MARKER,
            "cancellation_target": spec.CANCELLATION_TARGET,
            "cancellation_band": list(spec.CANCELLATION_BAND),
            "shifts": {name: {"start_time": shift["start_time"],
                              "end_time": shift["end_time"]}
                       for name, shift in spec.SHIFTS.items()},
        },
        "organizations": reference["organizations"],
        "branches": reference["branches"],
        "floors": reference["floors"],
        "departments": reference["departments"],
        "rooms": reference["rooms"],
        "doctors": reference["doctors"],
        "doctor_branches": reference["doctor_branches"],
        "schedules": schedules,
        "sessions": sessions,
        "staff_users": staff_users,
        "staff_doctor_assignments": staff_doctor_assignments,
        "queue_displays": queue_displays,
        "queue_display_doctors": queue_display_doctors,
        "patients": patients,
        "appointments": appointments,
        "queue_entries": queue_entries,
    }


# ---------------------------------------------------------------------------
# Reporting
# ---------------------------------------------------------------------------

def _bump(counter, key):
    counter[key] = counter.get(key, 0) + 1


def summarise(plan):
    """The validation report W1.2 asks for: counts and the realised cancellation %.

    Everything here is derived from the plan itself, so the same numbers can be
    printed for a dry run (``--plan``) and re-derived from the database afterwards
    (``--validate``); a difference between the two is a failed write, not a
    formatting quirk.
    """
    appointments = plan["appointments"]
    queue_entries = plan["queue_entries"]
    total = len(appointments)
    cancelled = sum(1 for a in appointments if a["status"] == "CANCELLED")
    percent = round(100.0 * cancelled / total, 2) if total else 0.0
    low, high = spec.CANCELLATION_BAND

    by_org, by_branch, by_doctor, by_date, by_shift, by_status = {}, {}, {}, {}, {}, {}
    for appointment in appointments:
        _bump(by_org, appointment["organization_id"])
        _bump(by_branch, appointment["branch_id"])
        _bump(by_doctor, appointment["doctor_id"])
        _bump(by_date, appointment["appointment_date"])
        _bump(by_shift, shift_of(appointment["start_time"]))
        _bump(by_status, appointment["status"])

    queue_by_status, queue_by_source, queue_by_doctor = {}, {}, {}
    for entry in queue_entries:
        _bump(queue_by_status, entry["status"])
        _bump(queue_by_source, entry["entry_source"])
        _bump(queue_by_doctor, entry["doctor_id"])

    anchor = plan["meta"]["anchor_date"]
    today_appointments = [a for a in appointments if a["appointment_date"] == anchor]
    today_queue = [e for e in queue_entries if e["date"] == anchor]

    staff_users = plan["staff_users"]
    displays = plan["queue_displays"]
    staff_by_role, staff_by_org = {}, {}
    for user in staff_users:
        _bump(staff_by_role, user["role"])
        _bump(staff_by_org, user["organization_id"])

    return {
        "scenario_id": plan["meta"]["scenario_id"],
        "scenario_version": plan["meta"]["scenario_version"],
        "seed": plan["meta"]["seed"],
        "days": plan["meta"]["days"],
        "start_date": plan["meta"]["start_date"],
        "end_date": plan["meta"]["end_date"],
        "anchor_date": anchor,
        "cancellation_target_percent": round(100.0 * spec.CANCELLATION_TARGET, 2),
        "cancellation_percent": percent,
        "cancellation_band_percent": [round(100.0 * low, 2), round(100.0 * high, 2)],
        "cancellation_within_band": (round(100.0 * low, 2) <= percent
                                     <= round(100.0 * high, 2)),
        "total_appointments": total,
        "cancelled_appointments": cancelled,
        "appointments_by_organisation": by_org,
        "appointments_by_branch": by_branch,
        "appointments_by_doctor": by_doctor,
        "appointments_by_date": by_date,
        "appointments_by_shift": by_shift,
        "appointments_by_status": by_status,
        "queue_entries_total": len(queue_entries),
        "queue_entries_by_status": queue_by_status,
        "queue_entries_by_source": queue_by_source,
        "queue_entries_by_doctor": queue_by_doctor,
        "anchor_day": {
            "appointments": len(today_appointments),
            "appointments_by_status": _tally(today_appointments, "status"),
            "queue_entries": len(today_queue),
            "queue_states": sorted({e["status"] for e in today_queue}),
        },
        "staff_users_total": len(staff_users),
        "staff_by_role": staff_by_role,
        "staff_by_organisation": staff_by_org,
        "staff_doctor_assignments_total": len(plan["staff_doctor_assignments"]),
        "queue_displays_total": len(displays),
        "display_scopes": _tally(displays, "scope_type"),
        "display_languages": _tally(displays, "language"),
        "display_doctor_memberships": len(plan["queue_display_doctors"]),
        "entities": {
            "organizations": len(plan["organizations"]),
            "branches": len(plan["branches"]),
            "floors": len(plan["floors"]),
            "departments": len(plan["departments"]),
            "rooms": len(plan["rooms"]),
            "doctors": len(plan["doctors"]),
            "doctor_branches": len(plan["doctor_branches"]),
            "schedules": len(plan["schedules"]),
            "sessions": len(plan["sessions"]),
            "staff_users": len(staff_users),
            "staff_doctor_assignments": len(plan["staff_doctor_assignments"]),
            "queue_displays": len(displays),
            "queue_display_doctors": len(plan["queue_display_doctors"]),
            "patients": len(plan["patients"]),
        },
    }


def _tally(rows, key):
    counter = {}
    for row in rows:
        _bump(counter, row[key])
    return counter


# ---------------------------------------------------------------------------
# Validation
# ---------------------------------------------------------------------------

def _by_id(rows, label, problems):
    """Index a collection by id, reporting bad and duplicate ids instead of raising."""
    indexed = {}
    for row in rows:
        key = row.get("id")
        if not isinstance(key, str) or not key.startswith(spec.ID_PREFIX):
            problems.append(f"{label}: id {key!r} does not start with "
                            f"{spec.ID_PREFIX!r}")
            continue
        if key in indexed:
            problems.append(f"{label}: duplicate id {key}")
        indexed[key] = row
    return indexed


def _add_once(seen, key, problems, message):
    """Record a uniqueness key; report the second occurrence."""
    if key in seen:
        problems.append(message)
    seen[key] = True


def validate_plan(plan, minimum_days=None):
    """Every invariant the dataset must satisfy, as a list of readable failures.

    An empty list means the plan satisfies the programme's acceptance claims — 90
    days, three tenants, morning/afternoon/evening shifts including 19:00–23:00, a
    20–30 % cancellation rate, the anchor-day queue states, tenant scoping and
    canonical token numbering — *and* the structural rules the product's own
    constraints enforce (a session's chamber belongs to its branch, an appointment
    starts inside a published session, a queue entry belongs to its appointment's
    doctor and day).

    ``minimum_days`` defaults to the 90-day requirement.  A caller that is
    deliberately building a **short** window (a fast integration test) passes a
    smaller number — or ``0`` — and still gets every structural check; the
    acceptance-window claim is the only thing it waives, and never silently.
    """
    minimum_days = spec.DEFAULT_DAYS if minimum_days is None else int(minimum_days)
    problems = []
    meta = plan.get("meta", {})
    organizations = _by_id(plan["organizations"], "organization", problems)
    branches = _by_id(plan["branches"], "branch", problems)
    floors = _by_id(plan["floors"], "floor", problems)
    departments = _by_id(plan["departments"], "department", problems)
    rooms = _by_id(plan["rooms"], "room", problems)
    doctors = _by_id(plan["doctors"], "doctor", problems)
    doctor_branches = _by_id(plan["doctor_branches"], "doctor_branch", problems)
    schedules = _by_id(plan["schedules"], "schedule", problems)
    sessions = _by_id(plan["sessions"], "session", problems)
    patients = _by_id(plan["patients"], "patient", problems)
    appointments = _by_id(plan["appointments"], "appointment", problems)
    queue_entries = _by_id(plan["queue_entries"], "queue_entry", problems)

    if meta.get("scenario_id") != spec.SCENARIO_ID:
        problems.append("meta: scenario_id is not the specification's id")
    if len(organizations) < 2:
        problems.append("the scenario must span more than one organization")

    # --- reference tree: tenant scoping -----------------------------------
    for branch in branches.values():
        if branch["organization_id"] not in organizations:
            problems.append(f"branch {branch['id']}: unknown organization")
    for label, rows in (("floor", floors), ("department", departments),
                        ("room", rooms)):
        for row in rows.values():
            branch = branches.get(row.get("branch_id"))
            if branch is None:
                problems.append(f"{label} {row['id']}: unknown branch")
            elif row["organization_id"] != branch["organization_id"]:
                problems.append(f"{label} {row['id']}: organization does not match "
                                "its branch")
    for room in rooms.values():
        floor_id = room.get("floor_id")
        if floor_id is not None:
            floor = floors.get(floor_id)
            if floor is None:
                problems.append(f"room {room['id']}: unknown floor")
            elif floor["branch_id"] != room["branch_id"]:
                problems.append(f"room {room['id']}: floor belongs to another branch")
        department_id = room.get("department_id")
        if department_id is not None:
            department = departments.get(department_id)
            if department is None:
                problems.append(f"room {room['id']}: unknown department")
            elif department["branch_id"] != room["branch_id"]:
                problems.append(f"room {room['id']}: department belongs to another "
                                "branch")

    # --- doctors and their branch assignments -----------------------------
    for doctor in doctors.values():
        if doctor["organization_id"] not in organizations:
            problems.append(f"doctor {doctor['id']}: unknown organization")
    primaries = {}
    for assignment in doctor_branches.values():
        doctor = doctors.get(assignment["doctor_id"])
        branch = branches.get(assignment["branch_id"])
        room = rooms.get(assignment["room_id"])
        if doctor is None or branch is None or room is None:
            problems.append(f"doctor_branch {assignment['id']}: unknown "
                            "doctor/branch/room")
            continue
        if branch["organization_id"] != doctor["organization_id"]:
            problems.append(f"doctor_branch {assignment['id']}: doctor and branch "
                            "belong to different organizations")
        if room["branch_id"] != branch["id"]:
            problems.append(f"doctor_branch {assignment['id']}: chamber is not in "
                            "the branch")
        if assignment["is_primary"]:
            primaries[doctor["id"]] = primaries.get(doctor["id"], 0) + 1
    for doctor_id, count in primaries.items():
        if count != 1:
            problems.append(f"doctor {doctor_id}: {count} primary branches "
                            "(the product requires exactly one)")

    problems.extend(_validate_schedule_tree(schedules, sessions, branches, rooms,
                                            doctors))
    _validate_appointments(plan, appointments, sessions, patients, problems)
    _validate_queue(queue_entries, appointments, patients, problems)
    _validate_staff_and_displays(plan, organizations, branches, departments, rooms,
                                 doctors, doctor_branches, problems)
    _scan_for_credentials(plan, problems)
    _validate_coverage(plan, appointments, queue_entries, patients, problems,
                      minimum_days)
    return problems


def _validate_schedule_tree(schedules, sessions, branches, rooms, doctors):
    """Schedules and sessions: ownership, windows, and the two start-time guarantees."""
    problems = []
    for schedule in schedules.values():
        doctor = doctors.get(schedule["doctor_id"])
        if doctor is None:
            problems.append(f"schedule {schedule['id']}: unknown doctor")
        elif schedule["organization_id"] != doctor["organization_id"]:
            problems.append(f"schedule {schedule['id']}: organization does not match "
                            "its doctor")
        if schedule["branch_id"] not in branches:
            problems.append(f"schedule {schedule['id']}: unknown branch")

    room_starts = {}
    doctor_starts = {}
    for session in sessions.values():
        branch = branches.get(session["branch_id"])
        room = rooms.get(session["room_id"])
        doctor = doctors.get(session["doctor_id"])
        schedule = schedules.get(session["schedule_id"])
        if None in (branch, room, doctor, schedule):
            problems.append(f"session {session['id']}: unknown "
                            "branch/room/doctor/schedule")
            continue
        if session["organization_id"] != doctor["organization_id"]:
            problems.append(f"session {session['id']}: organization does not match "
                            "its doctor")
        if room["branch_id"] != session["branch_id"]:
            problems.append(f"session {session['id']}: chamber is not in its branch")
        if schedule["doctor_id"] != session["doctor_id"]:
            problems.append(f"session {session['id']}: schedule belongs to another "
                            "doctor")
        if _minutes(session["end_time"]) <= _minutes(session["start_time"]):
            problems.append(f"session {session['id']}: empty time window")
        if session["slot_duration_minutes"] <= 0:
            problems.append(f"session {session['id']}: slot duration must be positive")
        if int(session["max_patients"]) < 1:
            problems.append(f"session {session['id']}: max_patients must be >= 1")
        _add_once(room_starts,
                  (session["room_id"], session["day_of_week"],
                   session["start_time"]), problems,
                  f"session {session['id']}: the chamber already has a session at "
                  "that weekday and start")
        _add_once(doctor_starts,
                  (session["doctor_id"], session["day_of_week"],
                   session["start_time"]), problems,
                  f"session {session['id']}: the doctor already has a session at "
                  "that weekday and start")
    return problems


def _validate_appointments(plan, appointments, sessions, patients, problems):
    """Every appointment must sit inside the session it claims, in its own tenant."""
    start_date = date.fromisoformat(plan["meta"]["start_date"])
    end_date = date.fromisoformat(plan["meta"]["end_date"])
    for appointment in appointments.values():
        label = f"appointment {appointment['id']}"
        session = sessions.get(appointment["session_id"])
        patient = patients.get(appointment["patient_id"])
        if session is None:
            problems.append(f"{label}: unknown session")
            continue
        if patient is None:
            problems.append(f"{label}: unknown patient")
        elif patient["organization_id"] != appointment["organization_id"]:
            problems.append(f"{label}: patient belongs to another organization")
        if appointment["status"] not in APPOINTMENT_STATUSES:
            problems.append(f"{label}: unknown status {appointment['status']!r}")
        if session["doctor_id"] != appointment["doctor_id"]:
            problems.append(f"{label}: session belongs to another doctor")
        if session["branch_id"] != appointment["branch_id"]:
            problems.append(f"{label}: session is at another branch")
        if session["room_id"] != appointment["room_id"]:
            problems.append(f"{label}: chamber does not match its session")
        day = date.fromisoformat(appointment["appointment_date"])
        if not start_date <= day <= end_date:
            problems.append(f"{label}: date outside the scenario window")
        if day.weekday() != session["day_of_week"]:
            problems.append(f"{label}: the doctor has no session on that weekday")
        start = _minutes(appointment["start_time"])
        if not (_minutes(session["start_time"]) <= start
                < _minutes(session["end_time"])):
            problems.append(f"{label}: start is outside the session window")
        duration = session["slot_duration_minutes"]
        if (start - _minutes(session["start_time"])) % duration:
            problems.append(f"{label}: start is not on the slot grid")
        if shift_of(appointment["start_time"]) == "other":
            problems.append(f"{label}: start belongs to no shift")
        if int(appointment["serial_number"]) < 1:
            problems.append(f"{label}: serial_number must be positive")
        history = appointment.get("status_history") or []
        if not history or history[-1].get("to") != appointment["status"]:
            problems.append(f"{label}: status_history does not end at its status")


def _validate_queue(queue_entries, appointments, patients, problems):
    """Queue entries: one serial per doctor-day, canonical token, coherent status."""
    serials = {}
    positions = {}
    for entry in queue_entries.values():
        label = f"queue entry {entry['id']}"
        appointment = (appointments.get(entry["appointment_id"])
                       if entry["appointment_id"] else None)
        patient = patients.get(entry["patient_id"])
        if patient is None:
            problems.append(f"{label}: unknown patient")
        elif patient["organization_id"] != entry["organization_id"]:
            problems.append(f"{label}: patient belongs to another organization")
        if entry["status"] not in QUEUE_STATUSES:
            problems.append(f"{label}: unknown status {entry['status']!r}")
        if entry["serial"] != entry["position"]:
            problems.append(f"{label}: serial and position disagree")
        if entry["expected_token"] != token_for(entry["doctor_id"],
                                                entry["serial"]):
            problems.append(f"{label}: expected token is not token_for(serial)")
        _add_once(serials, (entry["doctor_id"], entry["date"], entry["serial"]),
                  problems, f"{label}: duplicate serial for that doctor and day")
        positions.setdefault((entry["doctor_id"], entry["date"]), []).append(
            entry["position"])
        if entry["appointment_id"]:
            if appointment is None:
                problems.append(f"{label}: unknown appointment")
                continue
            for field in ("doctor_id", "date", "organization_id", "patient_id"):
                if appointment[field if field != "date"
                               else "appointment_date"] != entry[field]:
                    problems.append(f"{label}: {field} disagrees with its "
                                    "appointment")
            expected = {
                "IN_QUEUE": ("waiting", "called", "skipped"),
                "IN_CONSULTATION": ("in_consultation",),
                "COMPLETED": ("completed",),
                "CANCELLED": ("cancelled",),
            }.get(appointment["status"], ())
            if expected and entry["status"] not in expected:
                problems.append(f"{label}: queue status {entry['status']!r} does "
                                f"not match appointment status "
                                f"{appointment['status']!r}")
        elif entry["entry_source"] != "walk_in":
            problems.append(f"{label}: an entry without an appointment must be a "
                            "walk-in")
    for key, values in positions.items():
        expected = list(range(1, len(values) + 1))
        if sorted(values) != expected:
            problems.append(f"queue entries for {key[0]} on {key[1]}: positions are "
                            f"not 1..{len(values)}")


#: Keys a synthetic plan must never carry.  A plan is printable, JSON-dumpable and
#: commit-safe precisely because it holds no credential — this list is what makes
#: that a checked property rather than a promise.
FORBIDDEN_PLAN_KEYS = ("password", "password_hash", "secret", "raw_token", "pepper")


def _scan_for_credentials(value, problems, path="plan"):
    """Walk the whole plan and report any credential-shaped key."""
    if isinstance(value, dict):
        for key, item in value.items():
            if str(key).lower() in FORBIDDEN_PLAN_KEYS:
                problems.append(f"{path}.{key}: a plan must never carry a credential")
            _scan_for_credentials(item, problems, f"{path}.{key}")
    elif isinstance(value, (list, tuple)):
        for position, item in enumerate(value):
            _scan_for_credentials(item, problems, f"{path}[{position}]")


def _validate_staff_and_displays(plan, organizations, branches, departments, rooms,
                                 doctors, doctor_branches, problems):
    """W1.1 close-out / W1.3: the accounts and the public boards must be sound.

    Checked here rather than only by the database, because the database is not
    available in the window this generator is often run from, and because these
    are *tenant-isolation* claims: a user scoped to another tenant's branch, or a
    display publishing another tenant's doctors, must fail before a single row is
    written.
    """
    users = _by_id(plan["staff_users"], "staff_user", problems)
    assignments = _by_id(plan["staff_doctor_assignments"], "staff_assignment", problems)
    displays = _by_id(plan["queue_displays"], "queue_display", problems)

    usernames, by_role_org, doctor_accounts = {}, {}, {}
    for user in users.values():
        label = f"staff_user {user['id']}"
        role = user["role"]
        if role not in spec.STAFF_ROLES:
            problems.append(f"{label}: role {role!r} is not a role this scenario seeds")
        if user["organization_id"] not in organizations:
            problems.append(f"{label}: unknown organization")
        _add_once(usernames, user["username"], problems,
                  f"{label}: duplicate username (usernames are global)")
        if not str(user.get("email") or "").endswith(
                "@" + spec.SYNTHETIC_EMAIL_DOMAIN):
            problems.append(f"{label}: e-mail is not in the reserved "
                            f"{spec.SYNTHETIC_EMAIL_DOMAIN} domain")
        branch_id = user.get("branch_id")
        if branch_id is not None:
            branch = branches.get(branch_id)
            if branch is None:
                problems.append(f"{label}: unknown branch")
            elif branch["organization_id"] != user["organization_id"]:
                problems.append(f"{label}: the account would be scoped to another "
                                "tenant's branch")
        if role in ("branch_admin", "receptionist", "assistant") and branch_id is None:
            problems.append(f"{label}: a {role} with no branch reaches nothing "
                            "(the product fails closed)")
        if role == "org_admin" and branch_id is not None:
            problems.append(f"{label}: an org_admin is organization-wide and must "
                            "not be pinned to one branch")
        doctor_id = user.get("doctor_id")
        if role in ("doctor", "assistant") and not doctor_id:
            problems.append(f"{label}: a {role} without a doctor assignment can "
                            "reach no queue")
        if role not in ("doctor", "assistant") and doctor_id:
            problems.append(f"{label}: only doctor/assistant accounts carry a doctor")
        if doctor_id:
            doctor = doctors.get(doctor_id)
            if doctor is None:
                problems.append(f"{label}: unknown doctor {doctor_id}")
            elif doctor["organization_id"] != user["organization_id"]:
                problems.append(f"{label}: the doctor belongs to another tenant")
            doctor_accounts.setdefault(doctor_id, []).append(user["id"])
        by_role_org.setdefault((user["organization_id"], role), []).append(user["id"])

    for org_id in organizations:
        for role in spec.STAFF_ROLES:
            if (org_id, role) not in by_role_org:
                problems.append(f"organization {org_id}: no {role} account "
                                "(role coverage is not met)")
    for doctor_id in doctors:
        if doctor_id not in doctor_accounts:
            problems.append(f"doctor {doctor_id}: no account, so that doctor's "
                            "journey cannot be demonstrated")

    assigned_pairs = {}
    for assignment in assignments.values():
        label = f"staff_assignment {assignment['id']}"
        user = users.get(assignment["staff_user_id"])
        doctor = doctors.get(assignment["doctor_id"])
        if user is None or doctor is None:
            problems.append(f"{label}: unknown staff user or doctor")
            continue
        if user["organization_id"] != assignment["organization_id"]:
            problems.append(f"{label}: the staff user belongs to another organization")
        if doctor["organization_id"] != assignment["organization_id"]:
            problems.append(f"{label}: the doctor belongs to another organization")
        if user.get("doctor_id") != assignment["doctor_id"]:
            problems.append(f"{label}: does not match the account's doctor")
        _add_once(assigned_pairs, (assignment["staff_user_id"],
                                   assignment["doctor_id"]), problems,
                  f"{label}: duplicate assignment")
    for doctor_id, account_ids in doctor_accounts.items():
        for account_id in account_ids:
            if (account_id, doctor_id) not in assigned_pairs:
                problems.append(f"staff_user {account_id}: no active assignment "
                                f"row for doctor {doctor_id}")

    # --- public boards: scope, language and tenant ------------------------
    codes, scopes, languages = {}, {}, {}
    for display in displays.values():
        label = f"queue_display {display['id']}"
        branch = branches.get(display["branch_id"])
        if branch is None:
            problems.append(f"{label}: unknown branch")
            continue
        if branch["organization_id"] != display["organization_id"]:
            problems.append(f"{label}: the display would publish another tenant's "
                            "branch")
        if branch["organization_id"] not in organizations:
            problems.append(f"{label}: unknown organization")
        if display["language"] not in spec.DISPLAY_LANGUAGES:
            problems.append(f"{label}: language {display['language']!r} is not "
                            "supported")
        scope_type = display["scope_type"]
        if scope_type not in spec.DISPLAY_SCOPES:
            problems.append(f"{label}: scope {scope_type!r} is not supported")
        if scope_type == "department":
            department = departments.get(display.get("department_id"))
            if department is None:
                problems.append(f"{label}: a department scope with no department "
                                "would fall back to the whole branch")
            elif department["branch_id"] != display["branch_id"]:
                problems.append(f"{label}: the department is in another branch")
        if scope_type == "room":
            room = rooms.get(display.get("room_id"))
            if room is None:
                problems.append(f"{label}: a room scope with no chamber would fall "
                                "back to the whole branch")
            elif room["branch_id"] != display["branch_id"]:
                problems.append(f"{label}: the chamber is in another branch")
        if scope_type not in ("department", "room") and (
                display.get("department_id") or display.get("room_id")):
            problems.append(f"{label}: a {scope_type} scope must not carry a "
                            "department or chamber target")
        created_by = display.get("created_by")
        if created_by is not None:
            creator = users.get(created_by)
            if creator is None:
                problems.append(f"{label}: created_by names no seeded account")
            elif creator["organization_id"] != display["organization_id"]:
                problems.append(f"{label}: created_by belongs to another tenant")
        _add_once(codes, (display["branch_id"], display["code"]), problems,
                  f"{label}: duplicate code inside the branch")
        _bump(scopes, scope_type)
        _bump(languages, display["language"])

    if displays:
        for scope_type in spec.DISPLAY_SCOPES:
            if scope_type not in scopes:
                problems.append(f"no display uses the {scope_type} scope, so that "
                                "scope is not demonstrated")
        for language in spec.DISPLAY_LANGUAGES:
            if language not in languages:
                problems.append(f"no display publishes in {language!r}")

    display_ids = set(displays)
    memberships = plan["queue_display_doctors"]
    if not memberships:
        problems.append("no display has any doctor membership, so the doctors "
                        "scope publishes nothing")
    for row in memberships:
        label = f"display_membership {row['display_id']}/{row['doctor_id']}"
        display = displays.get(row["display_id"])
        doctor = doctors.get(row["doctor_id"])
        if display is None or doctor is None:
            problems.append(f"{label}: unknown display or doctor")
            continue
        if display["scope_type"] != "doctors":
            problems.append(f"{label}: only a doctors-scope display carries "
                            "membership")
        if doctor["organization_id"] != display["organization_id"]:
            problems.append(f"{label}: the doctor belongs to another tenant")
        if not any(item["doctor_id"] == doctor["id"]
                   and item["branch_id"] == display["branch_id"]
                   for item in doctor_branches.values()):
            problems.append(f"{label}: the doctor does not work in that branch")
    for display_id in display_ids:
        display = displays[display_id]
        if display["scope_type"] == "doctors" and not any(
                row["display_id"] == display_id for row in memberships):
            problems.append(f"queue_display {display_id}: a doctors scope with no "
                            "membership publishes an empty board")


def _validate_coverage(plan, appointments, queue_entries, patients, problems,
                       minimum_days):
    """The programme's acceptance claims, checked against the plan itself."""
    meta = plan["meta"]
    anchor = meta["anchor_date"]
    start = date.fromisoformat(meta["start_date"])
    end = date.fromisoformat(meta["end_date"])
    expected_days = (end - start).days + 1
    if meta["days"] != expected_days:
        problems.append("meta: days does not match the window")
    if minimum_days and expected_days < minimum_days:
        problems.append(f"the window covers {expected_days} days, fewer than the "
                        f"required {minimum_days}")
    if not start <= date.fromisoformat(anchor) <= end:
        problems.append("meta: the anchor day is outside the window")

    dates = sorted({a["appointment_date"] for a in appointments.values()})
    if not dates:
        problems.append("the plan has no appointments")
        return
    if date.fromisoformat(dates[0]) != start or date.fromisoformat(dates[-1]) != end:
        problems.append("appointments do not span the whole window")
    present = set(dates)
    missing = [(start + timedelta(days=offset)).isoformat()
               for offset in range(expected_days)
               if (start + timedelta(days=offset)).isoformat() not in present]
    if missing:
        problems.append(f"{len(missing)} day(s) have no appointment at all "
                        f"(first: {missing[0]})")

    total = len(appointments)
    cancelled = sum(1 for a in appointments.values() if a["status"] == "CANCELLED")
    percent = 100.0 * cancelled / total
    low, high = spec.CANCELLATION_BAND
    if not 100.0 * low <= percent <= 100.0 * high:
        problems.append(f"cancellation rate {percent:.2f}% is outside the "
                        f"{100.0 * low:.0f}-{100.0 * high:.0f}% band")

    shifts = {shift_of(a["start_time"]) for a in appointments.values()}
    for name in spec.SHIFTS:
        if name not in shifts:
            problems.append(f"no appointment in the {name} shift")
    evening = spec.SHIFTS["evening"]
    if (evening["start_time"], evening["end_time"]) != ("19:00", "23:00"):
        problems.append("the evening shift is not the required 19:00-23:00 window")

    states = {entry["status"] for entry in queue_entries.values()
              if entry["date"] == anchor}
    for required in spec.QUEUE_STATES_REQUIRED_TODAY:
        if required not in states:
            problems.append(f"the anchor day has no queue entry in state "
                            f"{required!r}")

    mobiles = {}
    for patient in patients.values():
        label = f"patient {patient['id']}"
        mobile = patient.get("mobile") or ""
        if not mobile.startswith(spec.SYNTHETIC_MOBILE_PREFIX):
            problems.append(f"{label}: mobile is outside the reserved synthetic "
                            "block")
        if len(mobile) != 11:
            problems.append(f"{label}: mobile is not in the canonical 11-digit form")
        _add_once(mobiles, mobile, problems,
                  f"{label}: duplicate synthetic mobile {mobile}")
        if patient.get("national_id"):
            problems.append(f"{label}: a synthetic patient must not carry a "
                            "national id")
        if patient.get("date_of_birth"):
            problems.append(f"{label}: a synthetic patient must not carry a "
                            "fabricated date of birth")
        if not patient.get("name"):
            problems.append(f"{label}: empty name")
        if spec.SYNTHETIC_ADDRESS_MARKER not in (patient.get("address") or ""):
            problems.append(f"{label}: address is not marked as synthetic")
