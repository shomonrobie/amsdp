"""Specification of the AMSDP 90-day synthetic demo scenario — W1.1.

What this module is
-------------------
The *declarative* half of the synthetic demo generator.  It holds the scenario
shape and nothing else: organisations, branches, facility structure, doctors,
their weekly sessions, the shift catalogue, the status mixes and the synthetic
identity rules.  ``seed/scenario_plan.py`` turns this specification into a
deterministic plan (no database, no clock, no randomness beyond a fixed seed) and
``seed/synthetic_scenario.py`` writes that plan into a scratch database through
the product's own models and the canonical token allocator.

Why it exists next to ``seed_demo.py``
-------------------------------------
``seed_demo.py`` is the **demo dataset** for the deployed demo: one organization,
two branches, a rolling week of appointments around today, and a hand-written
queue.  It answers "does the demo board look alive right now?".

The hackathon requirement is a different question: **at least 90 calendar days**
of appointment data across **multiple organisations and branches**, with morning,
afternoon and evening shifts (including 19:00–23:00), a **20–30 % cancellation
rate** and enough same-day queue state to demonstrate waiting, called, serving,
completed and cancelled.  Retrofitting that onto ``seed_demo.py`` would either
break the live demo board or turn one script into two programs with a mode flag.

So this module does **not** touch ``seed_demo.py``: different ids, different
scope, different entry point, and it writes only into a scratch database after an
explicit confirmation flag (see the runbook in
``docs/operations/AMSDP_Synthetic_Scenario_Runbook_V1.0.md``).

Synthetic-data guarantees (non-negotiable, BR §9 and programme §0.3)
-------------------------------------------------------------------
* **No real person is represented.**  Every patient identity is a combination
  drawn from fixed fictional name pools; nothing here was taken from a real
  record, and nothing is read from a database to build it.
* **Contact numbers live in a documented synthetic block.**  Every generated
  mobile number is ``019999`` + a five-digit serial (11 digits, the canonical
  national form ``common/phone.py`` accepts) — the block reserved for this
  dataset.  A number in that block is never a real subscriber's number by policy;
  the runbook says so, and operators must treat a call to one as a wrong number.
* **No fabricated identifiers.**  Patients carry no ``national_id`` (an invented
  NID would look like a real one), and doctor registration numbers are marked
  ``BMDC-SYN-`` so a screenshot can never be mistaken for a verified registration.
* **Every row is marked.**  ``created_by`` / ``added_by`` is ``scn-seed`` and every
  primary key starts with ``scn-``, so synthetic rows are identifiable in a
  database read and can be separated from real or demo rows without guessing.

Determinism
-----------
Everything below is a constant.  The plan's randomness comes from
``DEFAULT_SEED`` through ``random.Random`` instances created per (seed,
organisation, date) — see ``scenario_plan._day_rng`` — so the same seed and the
same ``today`` always produce byte-identical output, and changing one day's draws
cannot shift another day's.

The one input that is not a constant is ``today``: it fixes where the 90-day
window sits.  It is passed in explicitly by the caller (never read from a clock
inside the planner) so tests are reproducible and an operator can regenerate the
same window months later.
"""

# ---------------------------------------------------------------------------
# Scenario identity and parameters
# ---------------------------------------------------------------------------

#: Stable identifier for the dataset this module describes.
SCENARIO_ID = "amsdp-synthetic-90d"

#: Bumped only when the generated shape changes in a way that invalidates an
#: earlier dataset (a new branch, a changed status mix).  ``--validate`` reports
#: it so an operator can tell two datasets apart.
SCENARIO_VERSION = "1.0"

#: Fixed seed.  Changing it changes the mood of the dataset (which chamber is busy
#: on which evening), never its shape or its invariants.
DEFAULT_SEED = 20261201

#: The programme requirement: at least 90 calendar days.  See ``PAST_DAYS``.
DEFAULT_DAYS = 90

#: How much of the window lies *before* the anchor day: 45 past days, the anchor
#: day itself, then 44 future days.  Reporting needs more history than the booking
#: screen needs horizon, so the anchor day is deliberately not centred.
PAST_DAYS = 45

#: Target share of generated appointments that end in ``CANCELLED``.  The owner
#: requirement is 20–30 %; 25 % is the midpoint, applied as an exact per-day,
#: per-organisation quota (see ``scenario_plan._cancel_selection``) so the realised
#: rate is always inside the band rather than only on average.
CANCELLATION_TARGET = 0.25

#: The band the realised rate must land in.  Asserted by the plan validator and
#: printed by ``--validate``; a dataset outside it is a defect, not a preference.
CANCELLATION_BAND = (0.20, 0.30)

#: ``created_by`` / ``added_by`` marker on every row this generator writes.
SEED_MARKER = "scn-seed"

#: Prefix of every primary key the generator creates.
ID_PREFIX = "scn-"

#: Reserved synthetic mobile block: ``019999`` + five digits.
SYNTHETIC_MOBILE_PREFIX = "019999"

#: Appended to every synthetic patient address, so a record found in a database
#: dump identifies itself as demo data even without its primary key.
SYNTHETIC_ADDRESS_MARKER = "(synthetic demo record)"

#: Facility time zone — Asia/Dhaka, like every organization in this deployment
#: (``organizations.timezone`` default, BR §8).
FACILITY_TZ = "Asia/Dhaka"

# ---------------------------------------------------------------------------
# Shift catalogue
# ---------------------------------------------------------------------------
# The programme asks for morning, afternoon and evening shifts and names
# **19:00–23:00** explicitly as the evening shift.  The evening window is therefore
# exactly 19:00–23:00, not "late afternoon": the demo has to prove the product
# supports a chamber that starts when the working day elsewhere ends.
#
# ``fill`` is the range the planner draws a session's occupancy from, as a fraction
# of the session's slot seats.  Evening chambers are the busiest in Bangladesh
# (patients come after work), so they draw from a higher range — a modelling
# choice, not a business rule, and the reason the 19:00–23:00 requirement shows up
# on a dashboard instead of staying theoretical.
SHIFTS = {
    "morning": {
        "start_time": "08:00",
        "end_time": "12:00",
        "fill": (0.20, 0.55),
        "label": "Morning",
    },
    "afternoon": {
        "start_time": "14:00",
        "end_time": "18:00",
        "fill": (0.25, 0.60),
        "label": "Afternoon",
    },
    "evening": {
        "start_time": "19:00",
        "end_time": "23:00",
        "fill": (0.45, 0.85),
        "label": "Evening (19:00-23:00)",
    },
}

#: Share of session-days that draw no patients at all.  A generator that fills
#: every chamber every day produces a board no receptionist recognises, and it
#: hides the empty-state UI the demo also has to show.
EMPTY_SESSION_RATE = 0.08

#: Slot length in minutes per shift.  A 20-minute evening slot in a 4-hour chamber
#: is 12 seats; the morning clinic runs on 15-minute slots, as Bangladeshi
#: out-patient chambers usually do.
SHIFT_SLOT_MINUTES = {"morning": 15, "afternoon": 20, "evening": 20}

#: Seats per slot (``ScheduleSession.max_patients``).  Evening chambers are mostly
#: single-patient; a few take two, which is what makes the capacity-N path
#: (``SlotAllocation.seat_number``) visible in the dataset.
SHIFT_MAX_PATIENTS = {"morning": 1, "afternoon": 1, "evening": 2}

# ---------------------------------------------------------------------------
# Appointment status mixes
# ---------------------------------------------------------------------------
# Weights are relative, not fractions — the planner normalises them.  Every status
# is a key of ``appointment.main.VALID_TRANSITIONS`` (BR §18); the planner asserts
# that at build time, so a typo here fails the build instead of writing a status
# the product cannot display or transition.
#
# **past** — the visit already happened: mostly completed, a few no-shows and
# reschedules.
# **today** — the anchor day is a live board: it must contain every state the
# programme asks to demonstrate (waiting, called, serving, completed, cancelled),
# so the mix is spread on purpose rather than realistic.
# **future** — nothing has happened yet: bookings and confirmations.
STATUS_MIX_PAST = {
    "COMPLETED": 80,
    "NO_SHOW": 14,
    "RESCHEDULED": 6,
}
STATUS_MIX_TODAY = {
    "COMPLETED": 26,
    "IN_CONSULTATION": 10,
    "IN_QUEUE": 16,
    "CHECKED_IN": 12,
    "CONFIRMED": 14,
    "AWAITING_CONFIRMATION": 6,
    "BOOKED": 10,
    "NO_SHOW": 6,
}
STATUS_MIX_FUTURE = {
    "CONFIRMED": 45,
    "BOOKED": 30,
    "AWAITING_CONFIRMATION": 20,
    "RESCHEDULED": 5,
}

#: Booking channel per status, so the appointment log shows the channel a real
#: front desk would have used (reception books face to face, the portal leaves its
#: own trace, a cancellation most often arrives by phone).
BOOKING_SOURCE_BY_STATUS = {
    "BOOKED": "portal",
    "AWAITING_CONFIRMATION": "portal",
    "CONFIRMED": "phone",
    "CHECKED_IN": "reception",
    "IN_QUEUE": "reception",
    "IN_CONSULTATION": "reception",
    "COMPLETED": "reception",
    "NO_SHOW": "reception",
    "CANCELLED": "phone",
    "RESCHEDULED": "phone",
}

# ---------------------------------------------------------------------------
# Queue plan
# ---------------------------------------------------------------------------
#: Queue-entry status mix for the anchor day's *enqueued* appointments (those the
#: product considers in the queue: IN_QUEUE, IN_CONSULTATION, COMPLETED).
#: Statuses are the queuing service's own vocabulary (``queuing.main._TRANSITIONS``).
QUEUE_STATUS_MIX_TODAY = {
    "waiting": 55,
    "called": 25,
    "skipped": 20,
}

#: Queue states the anchor day must contain at least once, whatever the draw
#: produced — the programme's "waiting, called, serving, completed and cancelled"
#: demonstration, enforced rather than hoped for.  ``in_consultation`` and
#: ``completed`` follow from the appointment status mapping; the drawn states and
#: ``cancelled`` are guaranteed by a post-pass in the planner.
QUEUE_STATES_REQUIRED_TODAY = ("waiting", "called", "skipped", "in_consultation",
                              "completed", "cancelled")

#: How many days of *history* also get queue entries (completed visits), so the
#: queue reports and the DQD history are not empty on day one.
QUEUE_HISTORY_DAYS = 7

#: Walk-in patients enqueued on the anchor day without an appointment.  Walk-ins
#: are a first-class flow (BR §25) and the demo must show one; they are attributed
#: to doctors whose session is running that day.
WALK_IN_COUNT_TODAY = 4

#: Share of the anchor day's cancelled appointments that were cancelled *after*
#: check-in, i.e. that own a ``cancelled`` queue entry.  Real front desks see this
#: every evening; it is also the only honest way to produce the ``cancelled`` queue
#: state the programme asks to demonstrate.
CANCELLED_AFTER_CHECKIN_RATE = 0.20

# ---------------------------------------------------------------------------
# Synthetic patient identities
# ---------------------------------------------------------------------------
# Fictional name pools.  Combinations are drawn deterministically from these
# lists; no entry is a real patient, and no list was copied from a real dataset.
MALE_FIRST_NAMES = (
    "Abdul", "Anisur", "Ashiqur", "Delwar", "Faisal", "Habibur", "Jahangir",
    "Kamruzzaman", "Mahbubur", "Moinul", "Nazmul", "Rafiqul", "Shafiqul",
    "Sirajul", "Tariqul", "Zahirul", "Mizanur", "Nurul", "Rezaul", "Shahidul",
)

FEMALE_FIRST_NAMES = (
    "Afsana", "Bilkis", "Dilara", "Farzana", "Gulshan", "Hasina", "Ismat",
    "Jesmin", "Kohinoor", "Lutfun", "Mahmuda", "Nasima", "Parvin", "Rokeya",
    "Shamima", "Taslima", "Ummey", "Yasmin", "Zakera", "Ruma",
)

LAST_NAMES = (
    "Ahmed", "Akter", "Bhuiyan", "Chowdhury", "Das", "Ferdous", "Haque",
    "Hossain", "Islam", "Kabir", "Khan", "Mahmud", "Mia", "Molla", "Rahman",
    "Sarker", "Sheikh", "Siddique", "Talukder", "Uddin",
)

#: Synthetic patients per organisation.  Patients are *reused across appointments*
#: (a returning patient books a follow-up), which is what a real chamber looks
#: like; 60 per organisation is enough for realistic repetition without making one
#: patient account for dozens of visits.
PATIENTS_PER_ORG = 60

#: Age range drawn for a synthetic patient.  ``Patient.age`` is the reported age
#: (BR: used when the patient does not state a date of birth); no date of birth is
#: fabricated, because a made-up DOB is indistinguishable from a real one.
PATIENT_AGE_RANGE = (1, 82)

#: Street names used to compose synthetic addresses.  Every address ends with
#: :data:`SYNTHETIC_ADDRESS_MARKER`.
ADDRESS_STREETS = (
    "Demo Road", "Sample Lane", "Model Avenue", "Fixture Street", "Placeholder Road",
)

ADDRESS_AREAS = {
    "scn-org-101": ("Mirpur", "Uttara", "Mohammadpur", "Bashundhara"),
    "scn-org-201": ("Agrabad", "Nasirabad", "Khulshi", "Pahartali"),
    "scn-org-301": ("Zindabazar", "Ambarkhana", "Subid Bazar", "Tilagor"),
}

#: Doctor registration numbers are marked synthetic.  ``BMDC-SYN-`` cannot be
#: confused with a verified Bangladesh Medical & Dental Council number, so a
#: screenshot cannot imply a registration that was never checked.
SYNTHETIC_BMDC_PREFIX = "BMDC-SYN-"

# ---------------------------------------------------------------------------
# Organisations and branches
# ---------------------------------------------------------------------------
# Three organisations, because the programme asks for multiple hospitals/clinics
# and because tenant isolation is only demonstrable with more than one tenant.  All
# three are facilities a Bangladeshi patient would recognise as *types* of place (a
# private hospital, a diagnostic clinic with chambers, a community health centre)
# with fictional names.
ORGANIZATIONS = (
    {
        "id": "scn-org-101",
        "name": "Shastho Sheba General Hospital (Synthetic)",
        "code": "SCN-SSG-101",
        "timezone": FACILITY_TZ,
        "locale": "bn",
        "facility_type": "hospital",
        "address": "Plot 7, Demo Avenue, Mirpur, Dhaka (synthetic demo record)",
    },
    {
        "id": "scn-org-201",
        "name": "Prottasha Diagnostic & Clinic (Synthetic)",
        "code": "SCN-PDC-201",
        "timezone": FACILITY_TZ,
        "locale": "bn",
        "facility_type": "clinic",
        "address": "House 21, Sample Lane, Agrabad, Chattogram (synthetic demo record)",
    },
    {
        "id": "scn-org-301",
        "name": "Nirbhoy Community Health Centre (Synthetic)",
        "code": "SCN-NCH-301",
        "timezone": FACILITY_TZ,
        "locale": "en",
        "facility_type": "clinic",
        "address": "Road 3, Model Avenue, Zindabazar, Sylhet (synthetic demo record)",
    },
)

#: Two branches per organisation: one main branch and one satellite.  A doctor who
#: works at both (``scn-dr-116``) forces the generator to resolve the chamber per
#: *session* rather than per doctor — the same rule the product enforces.
BRANCHES = (
    {
        "id": "scn-br-111",
        "organization_id": "scn-org-101",
        "name": "Mirpur Main Branch",
        "code": "SSG-MIRPUR",
        "address": "Plot 7, Demo Avenue, Mirpur, Dhaka (synthetic demo record)",
        "phone": "01999910001",
    },
    {
        "id": "scn-br-112",
        "organization_id": "scn-org-101",
        "name": "Uttara Satellite Clinic",
        "code": "SSG-UTTARA",
        "address": "Sector 4, Sample Lane, Uttara, Dhaka (synthetic demo record)",
        "phone": "01999910002",
    },
    {
        "id": "scn-br-211",
        "organization_id": "scn-org-201",
        "name": "Agrabad Branch",
        "code": "PDC-AGRABAD",
        "address": "House 21, Sample Lane, Agrabad, Chattogram (synthetic demo record)",
        "phone": "01999920001",
    },
    {
        "id": "scn-br-212",
        "organization_id": "scn-org-201",
        "name": "Nasirabad Branch",
        "code": "PDC-NASIRABAD",
        "address": "Block B, Fixture Street, Nasirabad, Chattogram (synthetic demo record)",
        "phone": "01999920002",
    },
    {
        "id": "scn-br-311",
        "organization_id": "scn-org-301",
        "name": "Zindabazar Branch",
        "code": "NCH-ZINDA",
        "address": "Road 3, Model Avenue, Zindabazar, Sylhet (synthetic demo record)",
        "phone": "01999930001",
    },
    {
        "id": "scn-br-312",
        "organization_id": "scn-org-301",
        "name": "Ambarkhana Branch",
        "code": "NCH-AMBAR",
        "address": "Lane 2, Placeholder Road, Ambarkhana, Sylhet (synthetic demo record)",
        "phone": "01999930002",
    },
)

#: Facility floors.  The hierarchy is optional in the product (a single-room clinic
#: needs none of it), so it is modelled only where a branch genuinely has more than
#: one level — which is also what proves the generator does not assume the
#: structure exists everywhere.
FLOORS = (
    {"id": "scn-fl-111-0", "branch_id": "scn-br-111", "name": "Ground Floor",
     "code": "111-G", "level": 0, "description": "Reception, billing and child health"},
    {"id": "scn-fl-111-1", "branch_id": "scn-br-111", "name": "First Floor",
     "code": "111-1", "level": 1, "description": "Adult out-patient chambers"},
    {"id": "scn-fl-112-0", "branch_id": "scn-br-112", "name": "Ground Floor",
     "code": "112-G", "level": 0, "description": "Satellite clinic chambers"},
    {"id": "scn-fl-211-0", "branch_id": "scn-br-211", "name": "Ground Floor",
     "code": "211-G", "level": 0, "description": "General medicine chambers"},
    {"id": "scn-fl-211-1", "branch_id": "scn-br-211", "name": "First Floor",
     "code": "211-1", "level": 1, "description": "Gynae and obstetric chambers"},
    {"id": "scn-fl-212-0", "branch_id": "scn-br-212", "name": "Ground Floor",
     "code": "212-G", "level": 0, "description": "Orthopaedic and ENT chambers"},
    {"id": "scn-fl-311-0", "branch_id": "scn-br-311", "name": "Ground Floor",
     "code": "311-G", "level": 0, "description": "Family medicine chambers"},
    {"id": "scn-fl-312-0", "branch_id": "scn-br-312", "name": "Ground Floor",
     "code": "312-G", "level": 0, "description": "Paediatric and gynae chambers"},
)

#: Departments — two to three per branch, and every room below belongs to one.
DEPARTMENTS = (
    {"id": "scn-dp-111-med", "branch_id": "scn-br-111", "name": "General Medicine",
     "code": "111-MED", "description": "Adult out-patient medicine"},
    {"id": "scn-dp-111-card", "branch_id": "scn-br-111", "name": "Cardiology",
     "code": "111-CARD", "description": "Out-patient cardiology"},
    {"id": "scn-dp-111-ped", "branch_id": "scn-br-111", "name": "Pediatrics",
     "code": "111-PED", "description": "Child health and immunisation advice"},
    {"id": "scn-dp-112-med", "branch_id": "scn-br-112", "name": "General Medicine",
     "code": "112-MED", "description": "Satellite general medicine"},
    {"id": "scn-dp-112-derm", "branch_id": "scn-br-112", "name": "Dermatology",
     "code": "112-DERM", "description": "Skin and allergy clinic"},
    {"id": "scn-dp-211-med", "branch_id": "scn-br-211", "name": "General Medicine",
     "code": "211-MED", "description": "General medicine and diabetes follow-up"},
    {"id": "scn-dp-211-gyn", "branch_id": "scn-br-211", "name": "Gynecology & Obstetrics",
     "code": "211-GYN", "description": "Ante-natal and gynae out-patient"},
    {"id": "scn-dp-212-ortho", "branch_id": "scn-br-212", "name": "Orthopedics",
     "code": "212-ORTHO", "description": "Bone, joint and trauma clinic"},
    {"id": "scn-dp-212-ent", "branch_id": "scn-br-212", "name": "ENT",
     "code": "212-ENT", "description": "Ear, nose and throat clinic"},
    {"id": "scn-dp-311-fam", "branch_id": "scn-br-311", "name": "Family Medicine",
     "code": "311-FAM", "description": "Community family medicine"},
    {"id": "scn-dp-311-med", "branch_id": "scn-br-311", "name": "Medicine",
     "code": "311-MED", "description": "Adult medicine"},
    {"id": "scn-dp-312-ped", "branch_id": "scn-br-312", "name": "Pediatrics",
     "code": "312-PED", "description": "Child health"},
    {"id": "scn-dp-312-gyn", "branch_id": "scn-br-312", "name": "Gynecology",
     "code": "312-GYN", "description": "Gynae out-patient"},
)

#: Rooms — the only facility level a session and an appointment actually point at.
#: Fifteen rooms across six branches; ``room_type`` follows the product's vocabulary
#: and every room carries capacity 1 (one patient in the chair at a time), which is
#: what a consultation chamber is.
ROOMS = (
    {"id": "scn-rm-111-101", "branch_id": "scn-br-111", "floor_id": "scn-fl-111-1",
     "department_id": "scn-dp-111-med", "name": "Chamber 101", "code": "111-101",
     "room_type": "consultation", "capacity": 1},
    {"id": "scn-rm-111-102", "branch_id": "scn-br-111", "floor_id": "scn-fl-111-1",
     "department_id": "scn-dp-111-med", "name": "Chamber 102", "code": "111-102",
     "room_type": "consultation", "capacity": 1},
    {"id": "scn-rm-111-201", "branch_id": "scn-br-111", "floor_id": "scn-fl-111-1",
     "department_id": "scn-dp-111-card", "name": "Chamber 201", "code": "111-201",
     "room_type": "consultation", "capacity": 1},
    {"id": "scn-rm-111-301", "branch_id": "scn-br-111", "floor_id": "scn-fl-111-0",
     "department_id": "scn-dp-111-ped", "name": "Chamber 301", "code": "111-301",
     "room_type": "consultation", "capacity": 1},
    {"id": "scn-rm-112-101", "branch_id": "scn-br-112", "floor_id": "scn-fl-112-0",
     "department_id": "scn-dp-112-med", "name": "Chamber 101", "code": "112-101",
     "room_type": "consultation", "capacity": 1},
    {"id": "scn-rm-112-102", "branch_id": "scn-br-112", "floor_id": "scn-fl-112-0",
     "department_id": "scn-dp-112-derm", "name": "Chamber 102", "code": "112-102",
     "room_type": "consultation", "capacity": 1},
    {"id": "scn-rm-112-103", "branch_id": "scn-br-112", "floor_id": "scn-fl-112-0",
     "department_id": "scn-dp-112-med", "name": "Chamber 103", "code": "112-103",
     "room_type": "consultation", "capacity": 1},
    {"id": "scn-rm-211-101", "branch_id": "scn-br-211", "floor_id": "scn-fl-211-0",
     "department_id": "scn-dp-211-med", "name": "Chamber 101", "code": "211-101",
     "room_type": "consultation", "capacity": 1},
    {"id": "scn-rm-211-201", "branch_id": "scn-br-211", "floor_id": "scn-fl-211-1",
     "department_id": "scn-dp-211-gyn", "name": "Chamber 201", "code": "211-201",
     "room_type": "consultation", "capacity": 1},
    {"id": "scn-rm-212-101", "branch_id": "scn-br-212", "floor_id": "scn-fl-212-0",
     "department_id": "scn-dp-212-ortho", "name": "Chamber 101", "code": "212-101",
     "room_type": "consultation", "capacity": 1},
    {"id": "scn-rm-212-102", "branch_id": "scn-br-212", "floor_id": "scn-fl-212-0",
     "department_id": "scn-dp-212-ent", "name": "Chamber 102", "code": "212-102",
     "room_type": "consultation", "capacity": 1},
    {"id": "scn-rm-311-101", "branch_id": "scn-br-311", "floor_id": "scn-fl-311-0",
     "department_id": "scn-dp-311-fam", "name": "Chamber 101", "code": "311-101",
     "room_type": "consultation", "capacity": 1},
    {"id": "scn-rm-311-102", "branch_id": "scn-br-311", "floor_id": "scn-fl-311-0",
     "department_id": "scn-dp-311-med", "name": "Chamber 102", "code": "311-102",
     "room_type": "consultation", "capacity": 1},
    {"id": "scn-rm-312-101", "branch_id": "scn-br-312", "floor_id": "scn-fl-312-0",
     "department_id": "scn-dp-312-ped", "name": "Chamber 101", "code": "312-101",
     "room_type": "consultation", "capacity": 1},
    {"id": "scn-rm-312-102", "branch_id": "scn-br-312", "floor_id": "scn-fl-312-0",
     "department_id": "scn-dp-312-gyn", "name": "Chamber 102", "code": "312-102",
     "room_type": "consultation", "capacity": 1},
)

# ---------------------------------------------------------------------------
# Doctors
# ---------------------------------------------------------------------------
# Fourteen doctors.  ``branch_rooms`` is the chamber each doctor uses at each
# branch they work at, and ``primary_branch_id`` is where new bookings default —
# the product enforces "exactly one primary branch per doctor" with a partial
# unique index, so the data has to obey it too.
#
# ``bmdc_verification_status`` is ``verified`` for every synthetic doctor because
# the product refuses to make an unverified doctor schedulable (organisation
# registration policy).  The registration number is nevertheless marked
# ``BMDC-SYN-``: the *status* exists so the scheduling rules can be exercised, and
# the *number* exists so nobody can mistake it for a checked registration.
DOCTORS_ORG_101 = (
    {
        "id": "scn-dr-111", "organization_id": "scn-org-101",
        "name": "Dr. Rehana Kabir (Synthetic)", "mobile": "01999911001",
        "speciality": "General Medicine", "qualification": "MBBS, FCPS (Medicine)",
        "registration_number": "BMDC-SYN-11001",
        "bmdc_verification_status": "verified", "consultation_fee": 800.0,
        "locale": "bn", "primary_branch_id": "scn-br-111",
        "branch_rooms": {"scn-br-111": "scn-rm-111-101"},
    },
    {
        "id": "scn-dr-112", "organization_id": "scn-org-101",
        "name": "Dr. Imtiaz Ahmed (Synthetic)", "mobile": "01999911002",
        "speciality": "Cardiology", "qualification": "MBBS, MD (Cardiology)",
        "registration_number": "BMDC-SYN-11002",
        "bmdc_verification_status": "verified", "consultation_fee": 1500.0,
        "locale": "bn", "primary_branch_id": "scn-br-111",
        "branch_rooms": {"scn-br-111": "scn-rm-111-201"},
    },
    {
        "id": "scn-dr-113", "organization_id": "scn-org-101",
        "name": "Dr. Nusrat Jahan (Synthetic)", "mobile": "01999911003",
        "speciality": "Pediatrics", "qualification": "MBBS, DCH",
        "registration_number": "BMDC-SYN-11003",
        "bmdc_verification_status": "verified", "consultation_fee": 700.0,
        "locale": "bn", "primary_branch_id": "scn-br-111",
        "branch_rooms": {"scn-br-111": "scn-rm-111-301"},
    },
    {
        "id": "scn-dr-114", "organization_id": "scn-org-101",
        "name": "Dr. Mahfuz Rahman (Synthetic)", "mobile": "01999911004",
        "speciality": "General Medicine", "qualification": "MBBS",
        "registration_number": "BMDC-SYN-11004",
        "bmdc_verification_status": "verified", "consultation_fee": 600.0,
        "locale": "bn", "primary_branch_id": "scn-br-112",
        "branch_rooms": {"scn-br-112": "scn-rm-112-101"},
    },
    {
        "id": "scn-dr-115", "organization_id": "scn-org-101",
        "name": "Dr. Sharmin Sultana (Synthetic)", "mobile": "01999911005",
        "speciality": "Dermatology", "qualification": "MBBS, DDV",
        "registration_number": "BMDC-SYN-11005",
        "bmdc_verification_status": "verified", "consultation_fee": 900.0,
        "locale": "bn", "primary_branch_id": "scn-br-112",
        "branch_rooms": {"scn-br-112": "scn-rm-112-102"},
    },
    {
        # The two-branch doctor: Monday/Wednesday morning in Mirpur, Friday/Saturday
        # evening in Uttara.  This is the record that proves a booking's chamber is
        # resolved from the *session*, and that the evening shift honours 19:00-23:00
        # at a branch that is otherwise a morning chamber.
        "id": "scn-dr-116", "organization_id": "scn-org-101",
        "name": "Dr. Ashraful Alam (Synthetic)", "mobile": "01999911006",
        "speciality": "General Medicine", "qualification": "MBBS, MD (Internal Medicine)",
        "registration_number": "BMDC-SYN-11006",
        "bmdc_verification_status": "verified", "consultation_fee": 850.0,
        "locale": "bn", "primary_branch_id": "scn-br-111",
        "branch_rooms": {"scn-br-111": "scn-rm-111-102",
                         "scn-br-112": "scn-rm-112-103"},
    },
)

DOCTORS_ORG_201 = (
    {
        "id": "scn-dr-211", "organization_id": "scn-org-201",
        "name": "Dr. Tanvir Hasan (Synthetic)", "mobile": "01999921001",
        "speciality": "General Medicine", "qualification": "MBBS, FCPS (Medicine)",
        "registration_number": "BMDC-SYN-21001",
        "bmdc_verification_status": "verified", "consultation_fee": 900.0,
        "locale": "bn", "primary_branch_id": "scn-br-211",
        "branch_rooms": {"scn-br-211": "scn-rm-211-101"},
    },
    {
        "id": "scn-dr-212", "organization_id": "scn-org-201",
        "name": "Dr. Farhana Yasmin (Synthetic)", "mobile": "01999921002",
        "speciality": "Gynecology & Obstetrics", "qualification": "MBBS, FCPS (OBGYN)",
        "registration_number": "BMDC-SYN-21002",
        "bmdc_verification_status": "verified", "consultation_fee": 1000.0,
        "locale": "bn", "primary_branch_id": "scn-br-211",
        "branch_rooms": {"scn-br-211": "scn-rm-211-201"},
    },
    {
        "id": "scn-dr-213", "organization_id": "scn-org-201",
        "name": "Dr. Rubel Mia (Synthetic)", "mobile": "01999921003",
        "speciality": "Orthopedics", "qualification": "MBBS, MS (Ortho)",
        "registration_number": "BMDC-SYN-21003",
        "bmdc_verification_status": "verified", "consultation_fee": 1200.0,
        "locale": "bn", "primary_branch_id": "scn-br-212",
        "branch_rooms": {"scn-br-212": "scn-rm-212-101"},
    },
    {
        "id": "scn-dr-214", "organization_id": "scn-org-201",
        "name": "Dr. Sadia Islam (Synthetic)", "mobile": "01999921004",
        "speciality": "ENT", "qualification": "MBBS, MS (ENT)",
        "registration_number": "BMDC-SYN-21004",
        "bmdc_verification_status": "verified", "consultation_fee": 750.0,
        "locale": "bn", "primary_branch_id": "scn-br-212",
        "branch_rooms": {"scn-br-212": "scn-rm-212-102"},
    },
)

DOCTORS_ORG_301 = (
    {
        # Five evenings a week: the busiest chamber in the dataset, and the one a
        # demo presenter opens first because it always has a live queue.
        "id": "scn-dr-311", "organization_id": "scn-org-301",
        "name": "Dr. Nurul Amin (Synthetic)", "mobile": "01999931001",
        "speciality": "Family Medicine", "qualification": "MBBS, DFM",
        "registration_number": "BMDC-SYN-31001",
        "bmdc_verification_status": "verified", "consultation_fee": 500.0,
        "locale": "en", "primary_branch_id": "scn-br-311",
        "branch_rooms": {"scn-br-311": "scn-rm-311-101"},
    },
    {
        "id": "scn-dr-312", "organization_id": "scn-org-301",
        "name": "Dr. Ayesha Siddika (Synthetic)", "mobile": "01999931002",
        "speciality": "Medicine", "qualification": "MBBS, MD (Internal Medicine)",
        "registration_number": "BMDC-SYN-31002",
        "bmdc_verification_status": "verified", "consultation_fee": 700.0,
        "locale": "en", "primary_branch_id": "scn-br-311",
        "branch_rooms": {"scn-br-311": "scn-rm-311-102"},
    },
    {
        "id": "scn-dr-313", "organization_id": "scn-org-301",
        "name": "Dr. Kamrul Hasan (Synthetic)", "mobile": "01999931003",
        "speciality": "Pediatrics", "qualification": "MBBS, DCH",
        "registration_number": "BMDC-SYN-31003",
        "bmdc_verification_status": "verified", "consultation_fee": 600.0,
        "locale": "en", "primary_branch_id": "scn-br-312",
        "branch_rooms": {"scn-br-312": "scn-rm-312-101"},
    },
    {
        "id": "scn-dr-314", "organization_id": "scn-org-301",
        "name": "Dr. Tahmina Akter (Synthetic)", "mobile": "01999931004",
        "speciality": "Gynecology", "qualification": "MBBS, FCPS (OBGYN)",
        "registration_number": "BMDC-SYN-31004",
        "bmdc_verification_status": "verified", "consultation_fee": 800.0,
        "locale": "en", "primary_branch_id": "scn-br-312",
        "branch_rooms": {"scn-br-312": "scn-rm-312-102"},
    },
)

#: All synthetic doctors, in a stable order (the planner depends on it).
DOCTORS = DOCTORS_ORG_101 + DOCTORS_ORG_201 + DOCTORS_ORG_301

# ---------------------------------------------------------------------------
# Weekly sessions
# ---------------------------------------------------------------------------
# One row per (doctor, branch, weekday-set, shift); the planner expands each into
# one ``ScheduleSession`` per weekday in ``days``.  ``days`` uses the product's own
# convention — **0 = Monday … 6 = Sunday**, the same as
# ``ScheduleSession.day_of_week`` and the slot templates — so a mismatch cannot
# hide in a translation step.
#
# Two database constraints govern this table, and the data is written to obey them
# rather than to be repaired at insert time:
#
# * ``uq_session_room_start`` — one *active* session per (room, weekday, start).
#   Every doctor owns a distinct chamber at every branch they work at (see
#   ``branch_rooms``), so no two sessions can collide on a room.
# * ``uq_session_doctor_start`` — one *active* session per (doctor, weekday,
#   start).  ``scn-dr-116`` is the case that could break it: they work two
#   branches, but their Mirpur sessions are mornings and their Uttara sessions are
#   evenings, so no weekday carries two sessions of theirs at the same minute.
#
# The chamber for a session is ``DOCTORS[doctor].branch_rooms[branch]``; the
# department and floor are taken from that room.  A session therefore never has to
# state where it is held twice.
SESSIONS = (
    # --- Shastho Sheba General Hospital (scn-org-101) ----------------------
    {"doctor_id": "scn-dr-111", "branch_id": "scn-br-111", "days": (0, 2, 5),
     "shift": "evening"},
    {"doctor_id": "scn-dr-112", "branch_id": "scn-br-111", "days": (6, 1, 3),
     "shift": "evening"},
    {"doctor_id": "scn-dr-112", "branch_id": "scn-br-111", "days": (4,),
     "shift": "morning"},
    {"doctor_id": "scn-dr-113", "branch_id": "scn-br-111", "days": (6, 1, 3),
     "shift": "morning"},
    {"doctor_id": "scn-dr-113", "branch_id": "scn-br-111", "days": (5,),
     "shift": "afternoon"},
    {"doctor_id": "scn-dr-114", "branch_id": "scn-br-112", "days": (0, 2),
     "shift": "evening"},
    {"doctor_id": "scn-dr-114", "branch_id": "scn-br-112", "days": (5,),
     "shift": "morning"},
    {"doctor_id": "scn-dr-115", "branch_id": "scn-br-112", "days": (6, 1),
     "shift": "afternoon"},
    {"doctor_id": "scn-dr-115", "branch_id": "scn-br-112", "days": (3,),
     "shift": "evening"},
    {"doctor_id": "scn-dr-116", "branch_id": "scn-br-111", "days": (0, 2),
     "shift": "morning"},
    {"doctor_id": "scn-dr-116", "branch_id": "scn-br-112", "days": (4, 5),
     "shift": "evening"},
    # --- Prottasha Diagnostic & Clinic (scn-org-201) ----------------------
    {"doctor_id": "scn-dr-211", "branch_id": "scn-br-211", "days": (6, 1, 3),
     "shift": "evening"},
    {"doctor_id": "scn-dr-211", "branch_id": "scn-br-211", "days": (5,),
     "shift": "morning"},
    {"doctor_id": "scn-dr-212", "branch_id": "scn-br-211", "days": (0, 2, 5),
     "shift": "afternoon"},
    {"doctor_id": "scn-dr-212", "branch_id": "scn-br-211", "days": (4,),
     "shift": "evening"},
    {"doctor_id": "scn-dr-213", "branch_id": "scn-br-212", "days": (6, 1),
     "shift": "evening"},
    {"doctor_id": "scn-dr-213", "branch_id": "scn-br-212", "days": (3,),
     "shift": "morning"},
    {"doctor_id": "scn-dr-214", "branch_id": "scn-br-212", "days": (0, 2),
     "shift": "morning"},
    {"doctor_id": "scn-dr-214", "branch_id": "scn-br-212", "days": (5,),
     "shift": "evening"},
    # --- Nirbhoy Community Health Centre (scn-org-301) --------------------
    {"doctor_id": "scn-dr-311", "branch_id": "scn-br-311", "days": (6, 0, 1, 2, 3),
     "shift": "evening"},
    {"doctor_id": "scn-dr-312", "branch_id": "scn-br-311", "days": (6, 2),
     "shift": "afternoon"},
    {"doctor_id": "scn-dr-313", "branch_id": "scn-br-312", "days": (0, 3),
     "shift": "evening"},
    {"doctor_id": "scn-dr-313", "branch_id": "scn-br-312", "days": (5,),
     "shift": "morning"},
    {"doctor_id": "scn-dr-314", "branch_id": "scn-br-312", "days": (1, 4),
     "shift": "afternoon"},
    {"doctor_id": "scn-dr-314", "branch_id": "scn-br-312", "days": (6,),
     "shift": "morning"},
)

# ---------------------------------------------------------------------------
# Demo staff accounts and queue displays — W1.1 close-out / W1.3
# ---------------------------------------------------------------------------
# W1.1 required every organisation to carry *isolated users* and *more than one
# display scope/language*; W1.3 requires a role-based journey for each approved
# role.  Both are answered by the two tables below, and by nothing else: the
# synthetic dataset gets its own accounts, its own e-mail domain and its own
# display codes, so it never touches the deployed demo's accounts
# (``seed_demo.py``), which keep their existing credentials untouched.
#
# **No credential is in this file.**  A plan row never carries a password, a hash
# or a token: the writer reads a passphrase from the environment at write time
# (``AMSDP_SCENARIO_PASSWORD_<ROLE>``, falling back to
# ``AMSDP_SCENARIO_PASSWORD``), hashes it with bcrypt and stores only the hash.
# A plan is therefore safe to print, to dump to JSON and to commit — which is
# exactly why the planner is allowed to build it at all.

#: The roles the synthetic scenario creates an account for, in the order the
#: report lists them.  ``super_admin`` is deliberately absent: platform
#: administration is not a tenant journey, and the synthetic dataset must not
#: hand out a cross-tenant account.  Patients are absent for the same reason
#: W1.3 gives — a patient reaches their own record through the tracking-token
#: flow, never through a shared login.
STAFF_ROLES = ("org_admin", "branch_admin", "receptionist", "assistant", "doctor")

#: ``.invalid`` is reserved by RFC 2606 and can never resolve, so a synthetic
#: account's address cannot be mistaken for a real mailbox or harvested.
SYNTHETIC_EMAIL_DOMAIN = "synthetic.amsdp.invalid"

#: The locale each role's account is created in.  The Arabic-script majority of
#: the demo's staff works in Bangla, so every reception-facing role starts there;
#: administrators and doctors are given the locale their organization configures
#: (``scenario_plan._staff_accounts``), which is why they are not listed here.
STAFF_ROLE_LOCALE = {
    "org_admin": None,
    "branch_admin": "bn",
    "receptionist": "bn",
    "assistant": "bn",
}

#: The four display scopes the product supports (``QueueDisplay.scope_type``).
#: The scenario publishes one display of each, so a screen that shows the whole
#: branch and a screen that shows one chamber are both demonstrable.
DISPLAY_SCOPES = ("branch", "department", "doctors", "room")

#: Both board languages, because MD-12 makes language a per-display setting and
#: a single-language dataset cannot prove that.
DISPLAY_LANGUAGES = ("bn", "en")

#: Facility-owned footer wording per language.  A display publishes this
#: verbatim, so it is configuration — not patient data.
DISPLAY_FOOTERS = {
    "bn": "আপনার টোকেন হাতে রাখুন — ডাকলেই এগিয়ে আসুন",
    "en": "Please keep your token visible",
}
