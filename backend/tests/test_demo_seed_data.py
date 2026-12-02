"""The demo seed's data contract — realistic Bangladeshi synthetic data.

The owner's requirement is concrete: the seeded demonstration must look and behave
like a plausible Bangladeshi healthcare organisation, with people who could exist
and contact details that could not belong to anyone.  That is a property of the
*data*, not of the code that writes it, so it is asserted here without a database:
the module reads the seed's own tables, so a review of the demo data does not need
PostgreSQL, a browser or any key.

Where a requirement cannot be met by the current schema it is stated, not silently
dropped — see ``test_the_requirements_the_schema_cannot_express_are_named``.

Nothing here writes a row.  The one test that exercises a real seed lives in
``tests/test_seed_demo.py`` and is ``@pytest.mark.seed``.
"""
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from datetime import date

from seed import seed_demo

#: Bangladesh mobile numbers in canonical form (``common/phone.py``): 11 digits,
#: ``01`` then an operator digit ``3``–``9``.
BD_MOBILE = re.compile(r"^01[3-9]\d{8}$")

#: The one synthetic block the demo patients draw from.  Documented in the seed so a
#: reviewer can recognise the whole set at a glance.
PATIENT_MOBILE_BLOCK = "018112200"

CHILD_AGE_MAX = 17


def _ages_today(patient, today=None):
    """The patient's age in years — from the DOB when recorded, else the reported age."""
    today = today or date.today()
    if patient.get("dob"):
        born = date.fromisoformat(patient["dob"])
        return today.year - born.year - (
            (today.month, today.day) < (born.month, born.day))
    return patient.get("age")


# ---------------------------------------------------------------------------
# 1. Identities: names, sexes, ages, communities
# ---------------------------------------------------------------------------

def test_every_patient_has_a_plausible_name_sex_and_address():
    for patient in seed_demo.DEMO_PATIENTS:
        assert patient["name"].strip(), patient
        assert patient["sex"] in {"male", "female"}, patient
        assert len(patient["name"].split()) >= 2, patient["name"]
        assert patient["address"].strip(), patient["name"]
        # Bangladesh's districts/areas appear in the address, not a placeholder.
        assert "(synthetic" not in patient["address"].lower()


def test_no_patient_is_missing_both_a_dob_and_a_reported_age():
    """``Patient.age`` is the fallback *when* no DOB is disclosed — never both empty."""
    for patient in seed_demo.DEMO_PATIENTS:
        assert patient.get("dob") or patient.get("age"), patient["name"]


def test_ages_span_children_adults_and_older_people():
    ages = [_ages_today(p) for p in seed_demo.DEMO_PATIENTS]
    assert all(isinstance(a, int) and 0 < a < 120 for a in ages), ages

    children = [a for a in ages if a < CHILD_AGE_MAX]
    older = [a for a in ages if a >= 60]
    assert len(children) >= 5, f"only {len(children)} child patients: {sorted(ages)}"
    assert len(older) >= 3, f"only {len(older)} patients aged 60+: {sorted(ages)}"
    assert min(ages) <= 3 and max(ages) >= 70, (min(ages), max(ages))


def test_children_have_child_appropriate_names_and_ages():
    """A nine-year-old called "Md. Abdul Mannan" would be the giveaway of fake data."""
    for patient in seed_demo.DEMO_PATIENTS:
        age = _ages_today(patient)
        if age is None or age >= CHILD_AGE_MAX:
            continue
        assert age <= 13, (patient["name"], age)
        assert not patient["name"].startswith("Dr."), patient["name"]


def test_both_sexes_are_well_represented():
    sexes = [p["sex"] for p in seed_demo.DEMO_PATIENTS]
    male, female = sexes.count("male"), sexes.count("female")
    assert male >= 10 and female >= 10, (male, female)
    # Neither may be a token presence: the queue and the chambers show both.
    assert min(male, female) / len(sexes) >= 0.3, (male, female)


def test_the_communities_of_bangladesh_are_represented():
    """Bengali Muslim, Hindu, Buddhist and Christian households, by surname.

    The demo is not a census, but a Bangladeshi clinic waiting room that contained
    only one community would be immediately implausible to a Bangladeshi reviewer.
    """
    names = " ".join(p["name"] for p in seed_demo.DEMO_PATIENTS)
    hindu = [s for s in ("Das", "Roy", "Saha", "Deb", "Biswas", "Chakraborty")
             if re.search(rf"\b{s}\b", names)]
    assert len(hindu) >= 3, f"Hindu surnames present: {hindu}"
    assert re.search(r"\bBarua\b", names), "Buddhist (Barua) family missing"
    assert re.search(r"\bGomes\b", names), "Christian (Gomes) family missing"


def test_names_are_not_repeated():
    names = [p["name"] for p in seed_demo.DEMO_PATIENTS]
    assert len(names) == len(set(names)), "two patients share a name"



# ---------------------------------------------------------------------------
# 2. Contact details: Bangladeshi format, unique, and synthetic
# ---------------------------------------------------------------------------

def test_patient_mobiles_are_bangladeshi_and_canonical():
    for patient in seed_demo.DEMO_PATIENTS:
        assert BD_MOBILE.match(patient["mobile"]), patient["mobile"]


def test_patient_mobiles_are_unique_and_inside_one_synthetic_block():
    mobiles = [p["mobile"] for p in seed_demo.DEMO_PATIENTS]
    assert len(mobiles) == len(set(mobiles)), "duplicate patient mobile"
    assert all(m.startswith(PATIENT_MOBILE_BLOCK) for m in mobiles), (
        "the demo patient numbers must stay recognisable as one synthetic block")


def test_doctor_and_staff_mobiles_are_bangladeshi_and_unique():
    doctor_mobiles = [d["mobile"] for d in seed_demo.DEMO_DOCTORS]
    staff_mobiles = [s["mobile"] for s in seed_demo.DEMO_STAFF]
    for mobile in doctor_mobiles + staff_mobiles:
        assert BD_MOBILE.match(mobile), mobile
    combined = doctor_mobiles + staff_mobiles + [
        p["mobile"] for p in seed_demo.DEMO_PATIENTS]
    assert len(combined) == len(set(combined)), "a mobile number is used twice"


def test_every_staff_account_has_a_persons_name_not_a_role_label():
    roles = {s["role"] for s in seed_demo.DEMO_STAFF}
    for staff in seed_demo.DEMO_STAFF:
        name = staff["display_name"]
        assert name not in roles, f"'{name}' is a role, not a person"
        assert len(name.split()) >= 2, name
        assert name.strip().lower() not in {
            "super admin", "org admin", "branch admin", "receptionist",
            "doctor user", "assistant", "admin"}, name


def test_all_six_canonical_roles_are_seeded():
    assert {s["role"] for s in seed_demo.DEMO_STAFF} == {
        "super_admin", "org_admin", "branch_admin", "receptionist",
        "doctor", "assistant"}


def test_the_doctor_account_holds_the_name_of_the_doctor_it_is_assigned_to():
    doctor_id = next(a["doctor_id"] for a in seed_demo.DEMO_STAFF_DOCTOR_ASSIGNMENTS
                     if a["username"] == "doctor")
    doctor = next(d for d in seed_demo.DEMO_DOCTORS if d["id"] == doctor_id)
    account = next(s for s in seed_demo.DEMO_STAFF if s["username"] == "doctor")
    assert account["display_name"] == doctor["name"]


# ---------------------------------------------------------------------------
# 3. Referential integrity across the seed's own tables
# ---------------------------------------------------------------------------

def test_every_doctor_speciality_exists_in_the_catalogue():
    codes = {s["id"] for s in seed_demo.DEMO_SPECIALTIES}
    for doctor in seed_demo.DEMO_DOCTORS:
        assert doctor["specialty_ids"], doctor["id"]
        assert set(doctor["specialty_ids"]) <= codes, doctor["id"]


def test_every_doctor_chamber_exists_and_belongs_to_the_right_branch():
    rooms = {r["id"]: r for r in seed_demo.DEMO_ROOMS}
    for doctor in seed_demo.DEMO_DOCTORS:
        room = rooms[doctor["room_id"]]
        assert room["branch_id"] == doctor["branch_id"], (
            f"{doctor['id']} is assigned to {doctor['branch_id']} but chambers in "
            f"{room['branch_id']}")
        for extra in doctor.get("extra_branch_ids", []):
            assert extra in {b["id"] for b in seed_demo.DEMO_BRANCHES}


def test_branches_floors_departments_and_rooms_are_internally_consistent():
    branch_ids = {b["id"] for b in seed_demo.DEMO_BRANCHES}
    floor_ids = {f["id"] for f in seed_demo.DEMO_FLOORS}
    department_ids = {d["id"] for d in seed_demo.DEMO_DEPARTMENTS}

    for structure in seed_demo.DEMO_FLOORS + seed_demo.DEMO_DEPARTMENTS + \
            seed_demo.DEMO_ROOMS:
        assert structure["branch_id"] in branch_ids, structure["id"]
    for room in seed_demo.DEMO_ROOMS:
        assert room["floor_id"] in floor_ids, room["id"]
        assert room["department_id"] in department_ids, room["id"]
    for display in seed_demo.DEMO_DISPLAYS:
        assert display["branch_id"] in branch_ids, display["id"]
        if display.get("department_id"):
            assert display["department_id"] in department_ids, display["id"]


def test_branch_names_and_addresses_agree():
    """A branch called "Dhanmondi" at a Banani address is an incoherence."""
    for branch in seed_demo.DEMO_BRANCHES:
        if branch["kind"] != "branch":
            # The head office is an administrative address ("Head Office —
            # Gulshan"), not an area-named clinic: there is no area to match.
            continue
        area = branch["name"].replace(" Branch", "").strip()
        if area == "Main":
            continue
        assert area.lower() in branch["address"].lower(), (branch["name"],
                                                         branch["address"])


def test_the_headquarters_is_an_administration_address_without_chambers():
    headquarters = [b for b in seed_demo.DEMO_BRANCHES if b["kind"] == "headquarters"]
    assert len(headquarters) == 1, headquarters
    hq_id = headquarters[0]["id"]
    assert not [r for r in seed_demo.DEMO_ROOMS if r["branch_id"] == hq_id], (
        "the head office must not hold consultation chambers")
    assert len(seed_demo.OPERATING_BRANCH_IDS) == 4


def test_every_queue_entry_points_at_a_seeded_patient_and_doctor():
    patients = {p["mobile"] for p in seed_demo.DEMO_PATIENTS}
    doctors = {d["id"] for d in seed_demo.DEMO_DOCTORS}
    plan = seed_demo.plan_queues(PLAN_DAY)
    tokens = [(q["doctor_id"], q["date"], q["token"]) for q in plan]
    assert len(tokens) == len(set(tokens)), "duplicate token for one doctor/day"
    for entry in plan:
        assert entry["patient_mobile"] in patients, entry["token"]
        assert entry["doctor_id"] in doctors, entry["token"]
        assert entry["status"] in set(seed_demo.DEMO_QUEUE_STATES_REQUIRED), entry
        assert entry["entry_source"] in {"appointment", "walk_in"}, entry
        # A queue row that is not a walk-in must name the appointment it serves.
        assert (entry["appointment_id"] is not None) == (
            entry["entry_source"] == "appointment"), entry


def test_the_queue_positions_are_unique_per_doctor_and_day():
    seen = {}
    for entry in seed_demo.plan_queues(PLAN_DAY):
        key = (entry["doctor_id"], entry["date"], entry["position"])
        assert key not in seen, f"{entry['doctor_id']} has two rows at {key[2]}"
        seen[key] = entry["token"]


def test_the_six_queue_states_the_programme_requires_are_planned():
    states = {entry["status"] for entry in seed_demo.plan_queues(PLAN_DAY)
              if entry["date"] == PLAN_DAY}
    assert set(seed_demo.DEMO_QUEUE_STATES_REQUIRED) <= states, sorted(states)


def test_a_priority_entry_carries_its_reason_and_its_trail():
    flagged = [q for q in seed_demo.plan_queues(PLAN_DAY) if q.get("priority_level")]
    assert flagged, "the demo should show at least one facility priority entry"
    for entry in flagged:
        assert entry["priority_level"] == 1, "BR §28: priority is 0 or 1, not a scale"
        assert entry["priority_reason"].strip(), "a priority flag must say why"
        assert "clin" not in entry["priority_reason"].lower(), (
            "AMSDP never assesses clinical urgency (BR §28.5)")



# ---------------------------------------------------------------------------
# 4. The appointment plan: deterministic, in-hours, capacity-respecting
# ---------------------------------------------------------------------------

PLAN_DAY = date(2026, 12, 2)


def _plan(day=PLAN_DAY):
    return seed_demo.plan_appointments(day)


def test_the_plan_is_deterministic_for_a_given_day():
    first, second = _plan(), _plan()
    assert [(a["id"], a["doctor_id"], a["start_time"], a["status"])
            for a in first] == [(a["id"], a["doctor_id"], a["start_time"],
                                 a["status"]) for a in second]


def test_the_plan_spans_past_today_and_future_days():
    offsets = {a["date"].toordinal() - PLAN_DAY.toordinal() for a in _plan()}
    assert {o for o in offsets if o < 0}, "no past days in the plan"
    assert 0 in offsets, "no appointments today"
    assert {o for o in offsets if o > 0}, "no future days in the plan"


def test_the_plan_includes_the_lifecycle_states_the_demo_must_show():
    statuses = {a["status"] for a in _plan()}
    assert {"COMPLETED", "CANCELLED", "NO_SHOW", "BOOKED", "CONFIRMED",
            "CHECKED_IN", "IN_QUEUE", "AWAITING_CONFIRMATION"} <= statuses, statuses


def test_every_planned_appointment_resolves_to_a_seeded_patient_doctor_and_room():
    patients = {p["mobile"] for p in seed_demo.DEMO_PATIENTS}
    doctors = {d["id"] for d in seed_demo.DEMO_DOCTORS}
    rooms = {r["id"]: r for r in seed_demo.DEMO_ROOMS}
    names = {d["id"]: d["name"] for d in seed_demo.DEMO_DEPARTMENTS}
    for appointment in _plan():
        assert appointment["patient_mobile"] in patients
        assert appointment["doctor_id"] in doctors
        room = rooms[appointment["room_id"]]
        assert appointment["branch_id"] == room["branch_id"]
        assert appointment["department_name"] == names[room["department_id"]]


def test_no_slot_is_booked_beyond_its_published_capacity():
    counts = {}
    for appointment in _plan():
        key = (appointment["doctor_id"], appointment["date"],
               appointment["start_time"])
        counts[key] = counts.get(key, 0) + 1
    for (doctor_id, day, _slot), booked in counts.items():
        assert booked <= seed_demo._slot_capacity(doctor_id, day), (
            f"{doctor_id} on {day} has {booked} bookings in one slot")


def test_appointment_times_start_on_a_published_slot_inside_the_day():
    """Every start time is a slot of the doctor's own session, never invented."""
    for appointment in _plan():
        hhmm = appointment["start_time"]
        assert re.match(r"^\d{2}:\d{2}$", hhmm), hhmm
        hours, minutes = int(hhmm[:2]), int(hhmm[3:])
        assert 8 <= hours <= 22, hhmm
        assert hhmm in seed_demo._slot_times(
            appointment["doctor_id"], appointment["date"]), (
            appointment["doctor_id"], appointment["date"], hhmm)
        assert minutes % 5 == 0, hhmm


def test_no_appointment_is_placed_on_a_day_the_doctor_does_not_work():
    """A doctor's availability is the schedule, not the generator's convenience."""
    for appointment in _plan():
        sessions = seed_demo._sessions_on(
            appointment["doctor_id"], appointment["date"])
        assert sessions, (appointment["doctor_id"], appointment["date"])
        assert any(session["branch_id"] == appointment["branch_id"]
                   for session in sessions), appointment


def test_the_evening_window_the_programme_asks_for_is_published():
    """19:00–23:00 sessions exist, as the programme requires."""
    slots = [slot for template in seed_demo.DEMO_SCHEDULE_TEMPLATES
             for slot in template["slot_templates"]]
    assert any(slot["start_time"] >= "19:00" or slot["end_time"] > "21:00"
               for slot in slots), "no evening session in the schedule templates"
    assert any(slot["end_time"] >= "22:00" for slot in slots), (
        "no session runs to 22:00 or later")



# ---------------------------------------------------------------------------
# 5. Repeated execution: the seed's identity keys are stable
# ---------------------------------------------------------------------------

def test_every_seeded_row_has_a_stable_natural_key():
    """Re-running must find the existing row: one key per table, no duplicates.

    The seed's writers are ``ensure``-shaped — they look the row up and skip it — so
    the keys here are the ones those lookups use.  A duplicate inside the seed's own
    tables would make the second run insert a twin.
    """
    assert len({p["mobile"] for p in seed_demo.DEMO_PATIENTS}) == \
        len(seed_demo.DEMO_PATIENTS)
    assert len({d["id"] for d in seed_demo.DEMO_DOCTORS}) == \
        len(seed_demo.DEMO_DOCTORS)
    assert len({s["username"] for s in seed_demo.DEMO_STAFF}) == \
        len(seed_demo.DEMO_STAFF)
    assert len({t["id"] for t in seed_demo.DEMO_SCHEDULE_TEMPLATES}) == \
        len(seed_demo.DEMO_SCHEDULE_TEMPLATES)
    appointment_ids = [a["id"] for a in _plan()]
    assert len(appointment_ids) == len(set(appointment_ids))
    queue_ids = [(q["doctor_id"], q["date"], q["position"])
                 for q in seed_demo.plan_queues(PLAN_DAY)]
    assert len(queue_ids) == len(set(queue_ids))


# ---------------------------------------------------------------------------
# 6. What the schema cannot express — named, not hidden
# ---------------------------------------------------------------------------

def test_the_requirements_the_schema_cannot_express_are_named():
    """The gaps a reviewer would otherwise discover mid-demonstration.

    * **No nurse role.**  ``common.permissions.ROLE_HIERARCHY`` has six roles and
      none of them is a nurse; a nurse is seeded as ``assistant`` (the canonical
      role that checks patients in and reads symptoms), and the UI has no nursing
      surface to demonstrate.
    * **No Bangla name column.**  ``organizations``/``branches``/``doctors`` carry one
      ``name``; the bilingual content that exists is the speciality catalogue, the
      symptom catalogue and the queue-display footers.  A Bangla facility name would
      need a schema change and is not fabricated under a single column.
    * **No designation column.**  "Consultant, Cardiology" is not a field; the
      doctor's ``qualification`` + ``speciality`` are what the product records.
    * **No currency column.**  Fees are ``Float`` in BDT by convention — the product
      has no currency field, so the seed states BDT in its documentation instead of
      inventing one.
    """
    from common.permissions import ROLE_HIERARCHY
    assert "nurse" not in ROLE_HIERARCHY
    assert {s["role"] for s in seed_demo.DEMO_STAFF} <= set(ROLE_HIERARCHY)

    from common import models
    for model in (models.Organization, models.Branch, models.Doctor):
        columns = set(model.__table__.columns.keys())
        assert not any(c.endswith("_bn") or c.endswith("_bangla") for c in columns), (
            f"{model.__name__} unexpectedly gained a Bangla column — the seed should "
            "now populate it")
    doctor_columns = set(models.Doctor.__table__.columns.keys())
    assert "designation" not in doctor_columns
    assert "currency" not in doctor_columns
