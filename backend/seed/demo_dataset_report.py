"""Read-only report of the multi-branch demo dataset.

``python3 backend/seed/seed_demo.py --report`` prints this; the module can also be
imported (``dataset_report(session)``) so a test can assert on the same numbers the
operator reads.

Why it exists: the owner's completion requirement is *measurable* evidence — how
many branches, how many active logins per role and branch, how many doctors per
branch, how many appointments and queue rows per doctor, whether the data holds
together, and whether a second seed duplicated anything.  A green seed run proves
none of that, and an inspection of the Python module proves less.  This report
reads the database and answers each question with a count.

It is **read-only**: every query is a ``SELECT``, no session is committed, and no
test-safety key is required.  It works on PostgreSQL and on a SQLite scratch
database, which is how the test suite checks the writer's output.
"""

import os
import sys
from collections import Counter
from datetime import date

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from common.models import (                                           # noqa: E402
    Appointment, Branch, Doctor, DoctorBranch, DoctorSpecialty, Patient,
    QueueEntry, Schedule, StaffDoctorAssignment, StaffUser,
)
from common.timeutil import operational_today                         # noqa: E402

try:
    from seed import seed_demo
except ImportError:                                                   # script mode
    import seed_demo


#: Age bands the owner asked to see covered: children, adults, older people.
AGE_BANDS = (("0-12", 0, 12), ("13-17", 13, 17), ("18-39", 18, 39),
             ("40-59", 40, 59), ("60-79", 60, 79), ("80+", 80, 200))


def _age(patient, today):
    """The patient's age — from the recorded date of birth, else the reported age."""
    if patient.date_of_birth:
        try:
            born = date.fromisoformat(str(patient.date_of_birth)[:10])
        except ValueError:
            return patient.age
        return today.year - born.year - (
            (today.month, today.day) < (born.month, born.day))
    return patient.age


def _age_band(age):
    for label, low, high in AGE_BANDS:
        if age is not None and low <= age <= high:
            return label
    return "unknown"


def dataset_report(session):
    """Return the demo dataset as a dictionary of counts and checks."""
    org_id = seed_demo.DEMO_ORG["id"]
    today = operational_today(session, org_id)

    branches = session.query(Branch).filter(
        Branch.organization_id == org_id).order_by(Branch.id).all()
    staff = session.query(StaffUser).filter(
        StaffUser.organization_id == org_id).all()
    doctors = session.query(Doctor).filter(
        Doctor.organization_id == org_id).order_by(Doctor.id).all()
    patients = session.query(Patient).filter(
        Patient.organization_id == org_id).all()
    appointments = session.query(Appointment).filter(
        Appointment.organization_id == org_id).all()
    queue = session.query(QueueEntry).filter(
        QueueEntry.organization_id == org_id).all()
    schedules = session.query(Schedule).filter(
        Schedule.organization_id == org_id).all()
    assignments = session.query(StaffDoctorAssignment).filter(
        StaffDoctorAssignment.organization_id == org_id).all()
    doctor_branches = session.query(DoctorBranch).join(
        Doctor, Doctor.id == DoctorBranch.doctor_id).filter(
        Doctor.organization_id == org_id).all()
    specialties = session.query(DoctorSpecialty).all()

    branch_kind = {b.id: (b.config or {}).get("kind", "branch") for b in branches}
    staff_by_branch = Counter(s.branch_id for s in staff)
    doctors_by_branch = Counter(db.branch_id for db in doctor_branches
                                if db.status == "active")
    appointment_branch = Counter(a.branch_id for a in appointments)
    queue_branch = Counter(q.branch_id for q in queue)

    doctor_login = {}
    for assignment in assignments:
        if assignment.status != "active":
            continue
        user = next((s for s in staff if s.id == assignment.staff_user_id), None)
        if user is not None and user.role == "doctor":
            doctor_login[assignment.doctor_id] = user.username

    specialty_by_doctor = {}
    for link in specialties:
        specialty_by_doctor.setdefault(link.doctor_id, set()).add(link.specialty_id)

    doctor_rows = []
    for doctor in doctors:
        mine = [a for a in appointments if a.doctor_id == doctor.id]
        my_queue = [q for q in queue if q.doctor_id == doctor.id]
        branches_of = sorted({db.branch_id for db in doctor_branches
                              if db.doctor_id == doctor.id and db.status == "active"})
        doctor_rows.append({
            "id": doctor.id,
            "name": doctor.name,
            "speciality": doctor.speciality,
            "branches": branches_of,
            "login": doctor_login.get(doctor.id),
            "schedules": len([s for s in schedules if s.doctor_id == doctor.id]),
            "appointments": len(mine),
            "appointments_past": len([a for a in mine if a.appointment_date < today]),
            "appointments_today": len([a for a in mine if a.appointment_date == today]),
            "appointments_future": len([a for a in mine if a.appointment_date > today]),
            "queue": len(my_queue),
            "queue_today": len([q for q in my_queue if q.date == today]),
            "specialties": sorted(specialty_by_doctor.get(doctor.id, set())),
        })

    ages = [_age(p, today) for p in patients]
    age_bands = Counter(_age_band(age) for age in ages)
    sexes = Counter(p.sex for p in patients)

    appointment_days = sorted({a.appointment_date for a in appointments})

    # --- Referential integrity ------------------------------------------------
    sessions_by_doctor_weekday = {}
    for template in seed_demo.DEMO_SCHEDULE_TEMPLATES:
        for session in template["slot_templates"]:
            sessions_by_doctor_weekday.setdefault(
                (template["doctor_id"], session["day_of_week"]), []).append(session)

    outside_schedule = []
    for appointment in appointments:
        windows = sessions_by_doctor_weekday.get(
            (appointment.doctor_id, appointment.appointment_date.weekday()), [])
        if not appointment.start_time or not any(
                window["start_time"] <= appointment.start_time < window["end_time"]
                for window in windows):
            outside_schedule.append(appointment.id)

    doctor_branch_ids = {}
    for assignment in doctor_branches:
        doctor_branch_ids.setdefault(assignment.doctor_id, set()).add(
            assignment.branch_id)
    wrong_branch = [a.id for a in appointments
                    if a.branch_id not in doctor_branch_ids.get(a.doctor_id, set())]

    appointments_by_id = {a.id: a for a in appointments}
    orphan_queue = [q.id for q in queue
                    if q.entry_source != "walk_in"
                    and (q.appointment_id is None
                         or q.appointment_id not in appointments_by_id)]
    mismatched_queue = []
    for entry in queue:
        appointment = appointments_by_id.get(entry.appointment_id)
        if appointment is None:
            continue
        if (appointment.doctor_id != entry.doctor_id
                or appointment.patient_id != entry.patient_id
                or appointment.appointment_date != entry.date):
            mismatched_queue.append(entry.id)

    # --- Duplicate checks -----------------------------------------------------
    def duplicates(values):
        counts = Counter(values)
        return sorted(value for value, total in counts.items() if total > 1)

    duplicates_found = {
        "staff_usernames": duplicates([s.username for s in staff]),
        "staff_mobiles": duplicates([s.mobile for s in staff if s.mobile]),
        "patient_mobiles": duplicates([p.mobile for p in patients]),
        "appointment_tokens": duplicates(
            [(a.doctor_id, a.appointment_date, a.token_number) for a in appointments]),
        "appointment_serials": duplicates(
            [(a.doctor_id, a.appointment_date, a.serial_number) for a in appointments]),
        "queue_tokens": duplicates(
            [(q.doctor_id, q.date, q.token) for q in queue]),
        "queue_positions": duplicates(
            [(q.doctor_id, q.date, q.position) for q in queue]),
    }

    return {
        "today": today,
        "organisation": {"id": org_id, "name": seed_demo.DEMO_ORG["name"]},
        "branches": [{
            "id": b.id,
            "name": b.name,
            "code": b.code,
            "kind": branch_kind.get(b.id, "branch"),
            "staff": staff_by_branch.get(b.id, 0),
            "doctors": doctors_by_branch.get(b.id, 0),
            "appointments": appointment_branch.get(b.id, 0),
            "queue": queue_branch.get(b.id, 0),
        } for b in branches],
        "staff": {
            "total": len(staff),
            "active": len([s for s in staff if (s.status or "active") == "active"]),
            "by_role": dict(Counter(s.role for s in staff)),
            "by_branch": dict(staff_by_branch),
            "doctor_logins": len(doctor_login),
            "with_doctor_assignment": len([a for a in assignments
                                           if a.status == "active"]),
        },
        "doctors": doctor_rows,
        "patients": {
            "total": len(patients),
            "by_sex": dict(sexes),
            "by_age_band": {label: age_bands.get(label, 0)
                            for label, _lo, _hi in AGE_BANDS},
        },
        "appointments": {
            "total": len(appointments),
            "distinct_days": len(appointment_days),
            "first_day": appointment_days[0] if appointment_days else None,
            "last_day": appointment_days[-1] if appointment_days else None,
            "by_status": dict(Counter(a.status for a in appointments)),
            "by_branch": dict(appointment_branch),
            "today": len([a for a in appointments if a.appointment_date == today]),
        },
        "queue": {
            "total": len(queue),
            "today": len([q for q in queue if q.date == today]),
            "by_status": dict(Counter(q.status for q in queue)),
            "today_by_status": dict(Counter(q.status for q in queue
                                            if q.date == today)),
            "by_branch": dict(queue_branch),
            "walk_ins": len([q for q in queue if q.entry_source == "walk_in"]),
        },
        "integrity": {
            "appointments_outside_schedule": outside_schedule,
            "appointments_wrong_branch": wrong_branch,
            "queue_without_appointment": orphan_queue,
            "queue_mismatched_appointment": mismatched_queue,
        },
        "duplicates": duplicates_found,
    }


def print_report(session, stream=None):
    """Print the report as an operator-readable table. Returns 0 (exit code)."""
    stream = stream or sys.stdout
    report = dataset_report(session)

    def line(text=""):
        print(text, file=stream)

    line(f"AMSDP demo dataset — {report['organisation']['name']} "
         f"({report['organisation']['id']})")
    line(f"Facility operational day: {report['today'].isoformat()}")
    line()
    line(f"{'branch':13s} {'kind':12s} {'staff':>5s} {'doctors':>7s} "
         f"{'appts':>6s} {'queue':>5s}  name")
    for branch in report["branches"]:
        line(f"{branch['id']:13s} {branch['kind']:12s} {branch['staff']:5d} "
             f"{branch['doctors']:7d} {branch['appointments']:6d} {branch['queue']:5d}  "
             f"{branch['name']}")
    line()
    staff = report["staff"]
    line(f"Staff accounts: {staff['total']} ({staff['active']} active), "
         f"doctor logins: {staff['doctor_logins']}, "
         f"active doctor assignments: {staff['with_doctor_assignment']}")
    line("  by role: " + ", ".join(f"{role} {count}" for role, count in
                                   sorted(staff["by_role"].items())))
    line()
    patients = report["patients"]
    line(f"Patients: {patients['total']}  " +
         "  ".join(f"{sex} {count}" for sex, count in
                   sorted(patients["by_sex"].items())))
    line("  age bands: " + ", ".join(f"{band} {count}" for band, count in
                                     patients["by_age_band"].items()))
    line()
    appointments = report["appointments"]
    line(f"Appointments: {appointments['total']} across "
         f"{appointments['distinct_days']} day(s) "
         f"{appointments['first_day']} .. {appointments['last_day']}")
    line("  by status: " + ", ".join(f"{status} {count}" for status, count in
                                     sorted(appointments["by_status"].items())))
    queue = report["queue"]
    line(f"Queue rows: {queue['total']} ({queue['today']} today, "
         f"{queue['walk_ins']} walk-in)")
    line("  today by status: " + ", ".join(f"{status} {count}" for status, count in
                                           sorted(queue["today_by_status"].items())))
    line()
    line(f"{'doctor':28s} {'login':18s} {'branches':22s} {'pt':>3s} {'q':>3s} "
         f"{'appts':>5s} {'past':>4s} {'today':>5s} {'ahead':>5s}")
    for doctor in report["doctors"]:
        line(f"{doctor['name'][:28]:28s} {str(doctor['login'])[:18]:18s} "
             f"{','.join(doctor['branches'])[:22]:22s} {doctor['schedules']:3d} "
             f"{doctor['queue']:3d} {doctor['appointments']:5d} "
             f"{doctor['appointments_past']:4d} {doctor['appointments_today']:5d} "
             f"{doctor['appointments_future']:5d}")
    line()
    line("Integrity (each must be empty):")
    for name, rows in report["integrity"].items():
        line(f"  {name}: {len(rows)}" + (f"  e.g. {rows[:3]}" if rows else ""))
    line("Duplicates (each must be empty):")
    for name, rows in report["duplicates"].items():
        line(f"  {name}: {len(rows)}" + (f"  e.g. {rows[:3]}" if rows else ""))
    return 0


def main():
    from common.database import SessionFactory
    session = SessionFactory()
    try:
        return print_report(session)
    finally:
        session.close()


if __name__ == "__main__":
    sys.exit(main())
