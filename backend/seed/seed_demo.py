"""AMSDP Demonstration Seed Script - M1/M4, multi-branch demo dataset.

Idempotent, non-destructive by default. Creates one realistic Bangladeshi
hospital group with a headquarters and four operating branches:

- **One demo organization** (``Uposhak Hospital``), with a head-office branch for
  organisation-wide administration and oversight plus four operating branches
  (Gulshan Main, Dhanmondi, Uttara, Chattogram).  Every branch carries a real
  Bangladeshi address and a landline in the Dhaka or Chattogram form.
- A facility structure per operating branch: floors, departments, rooms (the
  head office has none — it is an administration address, not a chamber).
- An organization speciality catalogue (Bangla + English names).
- A bilingual, curated symptom catalogue (Bangla + English names and synonyms,
  ~60 common patient-reported symptoms) that the appointment booking form
  searches — see ``seed/symptom_catalogue.py`` for the source and its review
  status.  Nothing in it is a diagnosis.
- **Twenty-nine staff accounts** covering every supported role and every branch:
  super administrator, two organisation administrators (one of them the head of
  hospital operations), a branch administrator, a receptionist and a medical
  assistant for each operating branch, and **one login for every doctor**.
  Each account is a named synthetic person with the branch (and, for a doctor or
  an assistant, the doctor scope) the role actually needs.
- **Fourteen doctors** with BMDC numbers, structured specialities, chamber rooms
  and per-branch assignments (one doctor works at two branches).
- **Sixty patients** — men, women, boys and girls, elderly people, across
  Bangladesh's main communities and districts — with synthetic Bangladeshi
  mobile numbers and addresses.
- One schedule per doctor and branch, with weekday slot templates that include
  morning, afternoon and the 19:00–23:00 evening chamber.
- **Ninety calendar days of appointments** (89 past days, today, then a 7-day
  booking horizon), generated from those templates on every run so the demo
  never shows a stale board, with realistic statuses per day.
- **Today's live queue for every doctor on duty**, plus queue history for every
  doctor's most recent clinic, so waiting / called / serving / completed /
  skipped / cancelled are all demonstrable — and every entry is linked to a
  real appointment unless it is a walk-in, which the product supports.

Run: python3 backend/seed/seed_demo.py
  The ordinary run is guarded too (F-2 / approval A-3): it needs the three-key
  test-safety confirmation — AMSDP_TEST_MODE=seed, AMSDP_TEST_TARGET equal to the
  resolved DSN (no password) and AMSDP_TEST_CONFIRM naming the database — and
  refuses *before* opening a session without them. See .env.example.

Reset (development only): python3 backend/seed/seed_demo.py --reset
  Clears operational tables and re-seeds. Requires AMSDP_ALLOW_DESTRUCTIVE_SEED=1
  and refuses to run when AMSDP_ENV=production. The append-only audit trail
  (``audit_events``) is never deleted — see ``.clinerules`` §3 — and because it
  holds a foreign key to ``organizations``/``branches``, an organisation that has
  ever produced an audit record is kept as an audit-only husk. The reset prints
  how many rows it cleared and how many organisations it had to keep.

Refresh an existing database's demo identities (opt-in, never silent):
  python3 backend/seed/seed_demo.py --refresh-identity
  Brings the names, contacts, locale and demographics of the rows the seed owns up
  to date with this file's constants, printing every field group it changes.  Adds
  and deletes nothing, and writes no status, appointment or audit row.  Use it when
  the seed's own data improves and a re-seed would otherwise skip the existing rows.

Money: ``consultation_fee`` is in **BDT** (Taka).  The schema has no currency column,
so the unit is stated here rather than duplicated per row.
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import argparse, random, uuid, bcrypt
from datetime import datetime, timedelta, timezone
from sqlalchemy import or_
from common import test_safety
from common.database import SessionFactory
from common.models import (
    Organization, Branch, FacilityFloor, FacilityDepartment, FacilityRoom,
    Specialty, StaffUser, Doctor, DoctorBranch, DoctorSpecialty, Patient,
    Schedule, Appointment, AppointmentSymptom, QueueEntry, QueueSequence,
    SymptomCatalog, StaffDoctorAssignment, TrackingToken, QueueDisplay,
)
from common.queue_tokens import (numbering_prefix, prefix_collisions,
                                 resolve_numbering, token_for)
from common.timeutil import operational_today
try:
    from seed.symptom_catalogue import DEMO_SYMPTOMS, demo_symptom_rows
except ImportError:                       # script-mode import (python seed_demo.py)
    from symptom_catalogue import DEMO_SYMPTOMS, demo_symptom_rows


#: bcrypt cost factor for a freshly hashed demo credential.  12 is the deployment
#: default; the scratch-database test lowers it rather than spending a minute
#: hashing synthetic accounts, exactly as ``seed/synthetic_scenario.py`` does.
BCRYPT_ROUNDS = 12


DEMO_ORG = {"id": "demo-org-001", "name": "Uposhak Hospital", "code": "UPH-001",
    "timezone": "Asia/Dhaka", "locale": "bn", "facility_type": "hospital",
    "address": "House 12, Road 113, Gulshan 2, Dhaka 1212"}

#: Doctor ids in one place: the organisation's token-numbering configuration and
#: the demo's own doctors have to agree, so both read this.
DEMO_DOCTOR_IDS = tuple(f"demo-dr-{serial:03d}" for serial in range(1, 15))

#: Per-doctor token prefixes (MP-11 / finding F-W1-01).
#:
#: ``token_for()`` derives a prefix from ``doctor_id[:6]``, which is ``DEMO-D``
#: for **every** demo doctor — fourteen chambers issuing ``T-DEMO-D-001`` on the
#: same morning.  The product already supports per-doctor overrides
#: (``organizations.config["token_numbering"]``), so the demo configures them:
#: every seeded token is then both readable on a slip and byte-identical to what
#: ``allocate_daily_token()`` would issue for the same booking.  This
#: *incidentally* reproduces the token strings the pre-multi-branch demo already
#: printed for the main branch (``T-DR002-001``), so no issued slip changes.
DEMO_TOKEN_PREFIXES = {doctor_id: f"DR{doctor_id[-3:]}"
                       for doctor_id in DEMO_DOCTOR_IDS}

DEMO_ORG["config"] = {"token_numbering": {
    "mode": "daily", "scope": "doctor", "serial_width": 3,
    "doctor_prefixes": DEMO_TOKEN_PREFIXES}}

#: Branch names follow the area the branch is actually in — a Bangladeshi hospital
#: names its units that way ("Gulshan branch", "Dhanmondi branch"), and a branch whose
#: name and address disagree is exactly the kind of incoherence a demo reviewer
#: notices.  Landline numbers use the Dhaka form (+880 2 XXXXXXXX) or the
#: Chattogram form (+880 31 XXXXXXX); they are demo values like every other number
#: in this file and are never dialled by the product.
#:
#: ``kind`` is the one thing the schema has no column for: ``headquarters`` marks
#: the administrative address the organisation is registered at.  It is stored in
#: ``branches.config`` (never as a new tenant column) and is what the demo guide
#: and the dataset report key on.
DEMO_BRANCHES = [
    {"id": "demo-br-hq", "name": "Head Office — Gulshan", "code": "BR-UPH-HQ",
     "address": "House 12, Road 113, Gulshan 2, Dhaka 1212",
     "phone": "+880-2-55667800", "kind": "headquarters"},
    {"id": "demo-br-001", "name": "Main Branch", "code": "BR-UPH-001",
     "address": "House 12, Road 113, Gulshan 2, Dhaka 1212",
     "phone": "+880-2-55667801", "kind": "branch"},
    {"id": "demo-br-002", "name": "Dhanmondi Branch", "code": "BR-UPH-002",
     "address": "House 45, Road 27 (Old), Dhanmondi, Dhaka 1209",
     "phone": "+880-2-55667802", "kind": "branch"},
    {"id": "demo-br-003", "name": "Uttara Branch", "code": "BR-UPH-003",
     "address": "Plot 21, Road 7, Sector 4, Uttara, Dhaka 1230",
     "phone": "+880-2-55667803", "kind": "branch"},
    {"id": "demo-br-004", "name": "Chattogram Branch", "code": "BR-UPH-004",
     "address": "104 Agrabad Commercial Area, Agrabad, Chattogram 4100",
     "phone": "+880-31-2556784", "kind": "branch"},
]

#: Convenience views: the head office and the branches that actually see patients.
HQ_BRANCH_ID = "demo-br-hq"
OPERATING_BRANCH_IDS = tuple(b["id"] for b in DEMO_BRANCHES
                             if b["kind"] != "headquarters")


# --- Facility structure (AMSDP-FACILITY-DOCTOR-01) ---------------------------
# Real chambers are organised the way a Bangladeshi hospital or diagnostic
# centre actually is: a building with floors, departments spread across those
# floors, and numbered rooms inside them.  A booking snapshots the room, so the
# demo needs the tree to exist before the appointments are created.
DEMO_FLOORS = [
    {"id": "demo-fl-br1-0", "branch_id": "demo-br-001", "name": "Ground Floor",
     "code": "BR1-G", "level": 0,
     "description": "Reception, billing, pharmacy and the emergency bay"},
    {"id": "demo-fl-br1-1", "branch_id": "demo-br-001", "name": "First Floor",
     "code": "BR1-1", "level": 1, "description": "Out-patient consultation chambers"},
    {"id": "demo-fl-br1-2", "branch_id": "demo-br-001", "name": "Second Floor",
     "code": "BR1-2", "level": 2, "description": "Diagnostics, imaging and procedures"},
    {"id": "demo-fl-br2-0", "branch_id": "demo-br-002", "name": "Ground Floor",
     "code": "BR2-G", "level": 0, "description": "Clinic chambers and waiting lounge"},
    {"id": "demo-fl-br2-1", "branch_id": "demo-br-002", "name": "First Floor",
     "code": "BR2-1", "level": 1, "description": "Evening chambers and diagnostics"},
    {"id": "demo-fl-br3-0", "branch_id": "demo-br-003", "name": "Ground Floor",
     "code": "BR3-G", "level": 0, "description": "Reception, pharmacy and general chambers"},
    {"id": "demo-fl-br3-1", "branch_id": "demo-br-003", "name": "First Floor",
     "code": "BR3-1", "level": 1, "description": "Cardiology and diagnostic chambers"},
    {"id": "demo-fl-br4-0", "branch_id": "demo-br-004", "name": "Ground Floor",
     "code": "BR4-G", "level": 0, "description": "Out-patient chambers and child health"},
    {"id": "demo-fl-br4-1", "branch_id": "demo-br-004", "name": "First Floor",
     "code": "BR4-1", "level": 1, "description": "Orthopaedic and plaster room"},
]

DEMO_DEPARTMENTS = [
    {"id": "demo-dp-br1-card", "branch_id": "demo-br-001", "name": "Cardiology",
     "code": "BR1-CARD", "description": "Out-patient cardiology and ECG"},
    {"id": "demo-dp-br1-med", "branch_id": "demo-br-001", "name": "General Medicine",
     "code": "BR1-MED", "description": "General medicine and diabetes follow-up"},
    {"id": "demo-dp-br1-ped", "branch_id": "demo-br-001", "name": "Pediatrics",
     "code": "BR1-PED", "description": "Child health and immunisation advice"},
    {"id": "demo-dp-br1-ortho", "branch_id": "demo-br-001", "name": "Orthopedics",
     "code": "BR1-ORTHO", "description": "Bone, joint and trauma clinic"},
    {"id": "demo-dp-br1-gyn", "branch_id": "demo-br-001", "name": "Gynecology & Obstetrics",
     "code": "BR1-GYN", "description": "Ante-natal and gynae out-patient"},
    {"id": "demo-dp-br1-diag", "branch_id": "demo-br-001", "name": "Diagnostics",
     "code": "BR1-DIAG", "description": "Pathology, ultrasound and X-ray"},
    {"id": "demo-dp-br2-med", "branch_id": "demo-br-002", "name": "General Medicine",
     "code": "BR2-MED", "description": "Evening general medicine clinic"},
    {"id": "demo-dp-br2-gyn", "branch_id": "demo-br-002", "name": "Gynecology & Obstetrics",
     "code": "BR2-GYN", "description": "Gynae clinic"},
    {"id": "demo-dp-br2-ortho", "branch_id": "demo-br-002", "name": "Orthopedics",
     "code": "BR2-ORTHO", "description": "Orthopaedic follow-up clinic"},
    {"id": "demo-dp-br3-med", "branch_id": "demo-br-003", "name": "General Medicine",
     "code": "BR3-MED", "description": "General medicine and diabetes follow-up"},
    {"id": "demo-dp-br3-card", "branch_id": "demo-br-003", "name": "Cardiology",
     "code": "BR3-CARD", "description": "Out-patient cardiology and ECG"},
    {"id": "demo-dp-br4-ped", "branch_id": "demo-br-004", "name": "Pediatrics",
     "code": "BR4-PED", "description": "Child health and immunisation advice"},
    {"id": "demo-dp-br4-ortho", "branch_id": "demo-br-004", "name": "Orthopedics",
     "code": "BR4-ORTHO", "description": "Bone, joint and plaster clinic"},
]


DEMO_ROOMS = [
    {"id": "demo-rm-br1-101", "branch_id": "demo-br-001", "floor_id": "demo-fl-br1-1",
     "department_id": "demo-dp-br1-med", "name": "Chamber 101", "code": "BR1-101",
     "room_type": "consultation", "capacity": 1,
     "description": "General medicine chamber, morning shift"},
    {"id": "demo-rm-br1-102", "branch_id": "demo-br-001", "floor_id": "demo-fl-br1-1",
     "department_id": "demo-dp-br1-med", "name": "Chamber 102", "code": "BR1-102",
     "room_type": "consultation", "capacity": 1,
     "description": "General medicine chamber, evening shift"},
    {"id": "demo-rm-br1-201", "branch_id": "demo-br-001", "floor_id": "demo-fl-br1-1",
     "department_id": "demo-dp-br1-card", "name": "Chamber 201", "code": "BR1-201",
     "room_type": "consultation", "capacity": 1,
     "description": "Cardiology chamber with ECG machine"},
    {"id": "demo-rm-br1-202", "branch_id": "demo-br-001", "floor_id": "demo-fl-br1-1",
     "department_id": "demo-dp-br1-ped", "name": "Chamber 202", "code": "BR1-202",
     "room_type": "consultation", "capacity": 1,
     "description": "Pediatric chamber with a child-friendly waiting area"},
    {"id": "demo-rm-br1-203", "branch_id": "demo-br-001", "floor_id": "demo-fl-br1-1",
     "department_id": "demo-dp-br1-ortho", "name": "Chamber 203", "code": "BR1-203",
     "room_type": "consultation", "capacity": 1,
     "description": "Orthopedic chamber next to the plaster room"},
    {"id": "demo-rm-br1-204", "branch_id": "demo-br-001", "floor_id": "demo-fl-br1-1",
     "department_id": "demo-dp-br1-gyn", "name": "Chamber 204", "code": "BR1-204",
     "room_type": "consultation", "capacity": 1,
     "description": "Gynae and ante-natal chamber"},
    {"id": "demo-rm-br1-301", "branch_id": "demo-br-001", "floor_id": "demo-fl-br1-2",
     "department_id": "demo-dp-br1-diag", "name": "Ultrasound Room", "code": "BR1-301",
     "room_type": "diagnostic", "capacity": 1,
     "description": "Ultrasound and colour Doppler"},
    {"id": "demo-rm-br1-302", "branch_id": "demo-br-001", "floor_id": "demo-fl-br1-2",
     "department_id": "demo-dp-br1-diag", "name": "Pathology Lab", "code": "BR1-302",
     "room_type": "diagnostic", "capacity": 3,
     "description": "Sample collection and pathology bench"},
    {"id": "demo-rm-br2-101", "branch_id": "demo-br-002", "floor_id": "demo-fl-br2-0",
     "department_id": "demo-dp-br2-med", "name": "Chamber 101", "code": "BR2-101",
     "room_type": "consultation", "capacity": 1,
     "description": "Evening medicine chamber"},
    {"id": "demo-rm-br2-102", "branch_id": "demo-br-002", "floor_id": "demo-fl-br2-0",
     "department_id": "demo-dp-br2-gyn", "name": "Chamber 102", "code": "BR2-102",
     "room_type": "consultation", "capacity": 1,
     "description": "Gynae chamber"},
    {"id": "demo-rm-br2-201", "branch_id": "demo-br-002", "floor_id": "demo-fl-br2-1",
     "department_id": "demo-dp-br2-ortho", "name": "Chamber 201", "code": "BR2-201",
     "room_type": "consultation", "capacity": 1,
     "description": "Orthopaedic chamber and plaster room"},
    {"id": "demo-rm-br3-101", "branch_id": "demo-br-003", "floor_id": "demo-fl-br3-0",
     "department_id": "demo-dp-br3-med", "name": "Chamber 101", "code": "BR3-101",
     "room_type": "consultation", "capacity": 1,
     "description": "General medicine chamber, morning and afternoon shifts"},
    {"id": "demo-rm-br3-102", "branch_id": "demo-br-003", "floor_id": "demo-fl-br3-0",
     "department_id": "demo-dp-br3-med", "name": "Chamber 102", "code": "BR3-102",
     "room_type": "consultation", "capacity": 1,
     "description": "Evening general medicine chamber"},
    {"id": "demo-rm-br3-201", "branch_id": "demo-br-003", "floor_id": "demo-fl-br3-1",
     "department_id": "demo-dp-br3-card", "name": "Chamber 201", "code": "BR3-201",
     "room_type": "consultation", "capacity": 1,
     "description": "Cardiology chamber with ECG machine"},
    {"id": "demo-rm-br4-101", "branch_id": "demo-br-004", "floor_id": "demo-fl-br4-0",
     "department_id": "demo-dp-br4-ped", "name": "Chamber 101", "code": "BR4-101",
     "room_type": "consultation", "capacity": 1,
     "description": "Paediatric chamber with a child-friendly waiting area"},
    {"id": "demo-rm-br4-201", "branch_id": "demo-br-004", "floor_id": "demo-fl-br4-1",
     "department_id": "demo-dp-br4-ortho", "name": "Chamber 201", "code": "BR4-201",
     "room_type": "consultation", "capacity": 1,
     "description": "Orthopaedic chamber next to the plaster room"},
]

# --- Public queue displays (MP-35 / MP-38 / MD-01, MD-12, MD-17) --------------
# Two boards in the same branch, deliberately different in every dimension a
# facility can configure: scope, language, footer and published fields.  The
# demonstration (MP-40) needs two screens that cannot be mistaken for each other,
# and a new facility needs a working example to copy.
#
# Synthetic demo data only: this list is read by the demo seed, which refuses to
# run against a production environment.  Nothing here identifies a patient — a
# display is configuration, not data.
DEMO_DISPLAYS = [
    {
        "id": "demo-disp-br1-cardio",
        "branch_id": "demo-br-001",
        "name": "Cardiology Board",
        "code": "cardio",
        "language": "bn",
        "scope_type": "department",
        "department_id": "demo-dp-br1-card",
        "room_id": None,
        "footer_text": "কার্ডিওলজি বিভাগ — চেম্বার ২০১",
        "show_room": True,
        "show_estimated_wait": True,
        "show_waiting_count": True,
    },
    {
        "id": "demo-disp-br1-main",
        "branch_id": "demo-br-001",
        "name": "Main Waiting Hall",
        "code": "main-hall",
        "language": "en",
        "scope_type": "branch",
        "department_id": None,
        "room_id": None,
        "footer_text": "Please keep your token visible",
        "show_room": True,
        "show_estimated_wait": True,
        "show_waiting_count": True,
    },
    {
        # A second branch's board: the demonstration has to show that a board is
        # branch configuration, not a global setting.
        "id": "demo-disp-br2-main",
        "branch_id": "demo-br-002",
        "name": "Dhanmondi Waiting Lounge",
        "code": "br2-lounge",
        "language": "bn",
        "scope_type": "branch",
        "department_id": None,
        "room_id": None,
        "footer_text": "আপনার টোকেন সঙ্গে রাখুন",
        "show_room": True,
        "show_estimated_wait": False,
        "show_waiting_count": True,
    },
]


# --- Speciality catalogue ----------------------------------------------------
# A chamber lists specialities in both scripts: the English name prints on the
# token slip, the Bangla name is what the receptionist reads on screen.
DEMO_SPECIALTIES = [
    {"id": "demo-sp-card", "code": "cardiology", "name_en": "Cardiology",
     "name_bn": "হৃদরোগ", "sort_order": 1},
    {"id": "demo-sp-med", "code": "medicine", "name_en": "General Medicine",
     "name_bn": "মেডিসিন", "sort_order": 2},
    {"id": "demo-sp-ped", "code": "pediatrics", "name_en": "Pediatrics",
     "name_bn": "শিশু স্বাস্থ্য", "sort_order": 3},
    {"id": "demo-sp-ortho", "code": "orthopedics", "name_en": "Orthopedics",
     "name_bn": "অর্থোপেডিকস", "sort_order": 4},
    {"id": "demo-sp-gyn", "code": "gynecology", "name_en": "Gynecology & Obstetrics",
     "name_bn": "গাইনি ও প্রসূতি", "sort_order": 5},
    {"id": "demo-sp-ent", "code": "ent", "name_en": "ENT (Ear, Nose, Throat)",
     "name_bn": "নাক-কান-গলা", "sort_order": 6},
    {"id": "demo-sp-derm", "code": "dermatology", "name_en": "Dermatology",
     "name_bn": "চর্মরোগ", "sort_order": 7},
    {"id": "demo-sp-diag", "code": "diagnostics", "name_en": "Diagnostics",
     "name_bn": "ডায়াগনস্টিকস", "sort_order": 8},
]

# **Named people, not role labels.**  A demo that shows "Org Admin" as a person's
# name fails the first question a reviewer asks — *who is this?*  Each account keeps
# its stable username (documented in the demo guide) and carries a fictional
# Bangladeshi name, a mobile in the same synthetic block as the doctors', and the
# locale the persona would actually read.
#
# The table is the whole role map in one place:
#
# * **Head office** — the platform administrator (``super_admin``), the
#   organisation administrator (``org_admin``, org-wide by the role matrix) and the
#   head of hospital operations, also ``org_admin``: the matrix has no separate
#   "HQ administrator" role, so HQ oversight is expressed with the only org-wide
#   administrative role that exists rather than by inventing one.
# * **Each operating branch** — a ``branch_admin``, a ``receptionist`` and a
#   medical ``assistant``.  ``branch_admin`` is branch-scoped by the auth layer
#   (``common.auth.branch_accessible``), which is exactly what a branch manager is.
# * **Every doctor** — one ``doctor`` account, displayed under that doctor's own
#   name (two names for one person would be a defect), scoped to that doctor
#   through ``staff_doctor_assignments``.
#
# The historical six accounts (``admin``, ``org_admin``, ``br_admin``,
# ``receptionist``, ``doctor``, ``assistant``) are preserved with their usernames
# and are the head-office and main-branch personas, so the documented demo logins
# keep working.
DEMO_STAFF = [
    # --- Head office: organisation-wide administration and oversight -----------
    {"username": "admin", "role": "super_admin",
     "display_name": "Md. Shafiqur Rahman", "mobile": "01711000101", "locale": "en",
     "branch_id": HQ_BRANCH_ID},
    {"username": "org_admin", "role": "org_admin",
     "display_name": "Nusrat Jahan Chowdhury", "mobile": "01711000102", "locale": "bn",
     "branch_id": HQ_BRANCH_ID},
    {"username": "hq_admin", "role": "org_admin",
     "display_name": "Farhana Rashid", "mobile": "01711000103", "locale": "en",
     "branch_id": HQ_BRANCH_ID},
    # --- Main Branch (Gulshan) -------------------------------------------------
    {"username": "br_admin", "role": "branch_admin",
     "display_name": "Md. Tanvir Hasan", "mobile": "01711000104", "locale": "bn",
     "branch_id": "demo-br-001"},
    {"username": "receptionist", "role": "receptionist",
     "display_name": "Sabina Akter", "mobile": "01711000105", "locale": "bn",
     "branch_id": "demo-br-001"},
    {"username": "assistant", "role": "assistant",
     "display_name": "Rakibul Islam", "mobile": "01711000106", "locale": "bn",
     "branch_id": "demo-br-001", "doctor_id": "demo-dr-002"},
    # --- Dhanmondi Branch ------------------------------------------------------
    {"username": "dhanmondi_admin", "role": "branch_admin",
     "display_name": "Shahidul Alam", "mobile": "01711000107", "locale": "bn",
     "branch_id": "demo-br-002"},
    {"username": "dhanmondi_reception", "role": "receptionist",
     "display_name": "Ayesha Siddika", "mobile": "01711000108", "locale": "bn",
     "branch_id": "demo-br-002"},
    {"username": "dhanmondi_assistant", "role": "assistant",
     "display_name": "Md. Jashim Uddin", "mobile": "01711000109", "locale": "bn",
     "branch_id": "demo-br-002", "doctor_id": "demo-dr-004"},
    # --- Uttara Branch ---------------------------------------------------------
    {"username": "uttara_admin", "role": "branch_admin",
     "display_name": "Kazi Nazrul Islam", "mobile": "01711000110", "locale": "bn",
     "branch_id": "demo-br-003"},
    {"username": "uttara_reception", "role": "receptionist",
     "display_name": "Sumaiya Islam", "mobile": "01711000111", "locale": "bn",
     "branch_id": "demo-br-003"},
    {"username": "uttara_assistant", "role": "assistant",
     "display_name": "Tanjina Akter", "mobile": "01711000112", "locale": "bn",
     "branch_id": "demo-br-003", "doctor_id": "demo-dr-011"},
    # --- Chattogram Branch -----------------------------------------------------
    {"username": "chattogram_admin", "role": "branch_admin",
     "display_name": "A.K.M. Rafiqul Islam", "mobile": "01711000113", "locale": "bn",
     "branch_id": "demo-br-004"},
    {"username": "chattogram_reception", "role": "receptionist",
     "display_name": "Moushumi Chowdhury", "mobile": "01711000114", "locale": "bn",
     "branch_id": "demo-br-004"},
    {"username": "chattogram_assistant", "role": "assistant",
     "display_name": "Md. Imran Hossain", "mobile": "01711000115", "locale": "bn",
     "branch_id": "demo-br-004", "doctor_id": "demo-dr-013"},
    # --- One doctor login per doctor (username → the doctor it belongs to) -----
    {"username": "dr_fatima", "role": "doctor", "doctor_id": "demo-dr-001",
     "display_name": "Dr. Fatima Begum", "mobile": "01711000116", "locale": "bn",
     "branch_id": "demo-br-001"},
    {"username": "doctor", "role": "doctor", "doctor_id": "demo-dr-002",
     "display_name": "Dr. Kamal Hossain", "mobile": "01711000117", "locale": "en",
     "branch_id": "demo-br-001"},
    {"username": "dr_shahnaz", "role": "doctor", "doctor_id": "demo-dr-003",
     "display_name": "Dr. Shahnaz Rahman", "mobile": "01711000118", "locale": "bn",
     "branch_id": "demo-br-001"},
    {"username": "dr_anwar", "role": "doctor", "doctor_id": "demo-dr-004",
     "display_name": "Dr. Anwar Hossain", "mobile": "01711000119", "locale": "bn",
     "branch_id": "demo-br-002"},
    {"username": "dr_salma", "role": "doctor", "doctor_id": "demo-dr-005",
     "display_name": "Dr. Salma Khatun", "mobile": "01711000120", "locale": "bn",
     "branch_id": "demo-br-002"},
    {"username": "dr_mizanur", "role": "doctor", "doctor_id": "demo-dr-006",
     "display_name": "Dr. Mizanur Rahman", "mobile": "01711000121", "locale": "bn",
     "branch_id": "demo-br-001"},
    {"username": "dr_nasrin", "role": "doctor", "doctor_id": "demo-dr-007",
     "display_name": "Dr. Nasrin Akter", "mobile": "01711000122", "locale": "bn",
     "branch_id": "demo-br-001"},
    {"username": "dr_subrata", "role": "doctor", "doctor_id": "demo-dr-008",
     "display_name": "Dr. Subrata Kumar Das", "mobile": "01711000123", "locale": "en",
     "branch_id": "demo-br-001"},
    {"username": "dr_sabrina", "role": "doctor", "doctor_id": "demo-dr-009",
     "display_name": "Dr. Sabrina Chowdhury", "mobile": "01711000124", "locale": "bn",
     "branch_id": "demo-br-001"},
    {"username": "dr_tanvir", "role": "doctor", "doctor_id": "demo-dr-010",
     "display_name": "Dr. Tanvir Ahmed", "mobile": "01711000125", "locale": "en",
     "branch_id": "demo-br-001"},
    {"username": "dr_farhana", "role": "doctor", "doctor_id": "demo-dr-011",
     "display_name": "Dr. Farhana Yasmin", "mobile": "01711000126", "locale": "bn",
     "branch_id": "demo-br-003"},
    {"username": "dr_rezaul", "role": "doctor", "doctor_id": "demo-dr-012",
     "display_name": "Dr. Rezaul Karim", "mobile": "01711000127", "locale": "bn",
     "branch_id": "demo-br-003"},
    {"username": "dr_ayesha", "role": "doctor", "doctor_id": "demo-dr-013",
     "display_name": "Dr. Ayesha Siddika", "mobile": "01711000128", "locale": "bn",
     "branch_id": "demo-br-004"},
    {"username": "dr_absar", "role": "doctor", "doctor_id": "demo-dr-014",
     "display_name": "Dr. Nurul Absar", "mobile": "01711000129", "locale": "bn",
     "branch_id": "demo-br-004"},
]

#: Staff → doctor assignments the demo needs (PO-RBAC-01).  ``common.auth``
#: derives doctor scope from ``staff_doctor_assignments`` and, once that table
#: exists, refuses the legacy ``staff_users.doctor_id`` fallback — so without
#: these rows a doctor or assistant account reaches no queue at all.  The rows are
#: **derived** from :data:`DEMO_STAFF` (one active assignment per account that
#: names a ``doctor_id``), so a new doctor cannot be added without its scope.
def _staff_doctor_assignments():
    return [{"username": s["username"], "doctor_id": s["doctor_id"]}
            for s in DEMO_STAFF if s.get("doctor_id")]


DEMO_STAFF_DOCTOR_ASSIGNMENTS = _staff_doctor_assignments()


# Demo staff passwords are NOT stored in this repository.  Each account's
# password is read from AMSDP_DEMO_PASSWORD_<USERNAME> (for example
# AMSDP_DEMO_PASSWORD_ADMIN) and falls back to a single shared
# AMSDP_DEMO_PASSWORD — which is how one demonstration password is applied to
# every seeded account.  Put it in the gitignored .env file — see .env.example —
# and run this script through _tools/init_demo_env.sh.

#: Values that are an instruction to replace, not a password.  ``.env.example``
#: ships ``replace-me`` so that a forgotten edit is visible; without this guard the
#: seed hashed that placeholder verbatim and produced accounts whose "password" is
#: printed in the repository — a demo that looks seeded and cannot be signed into
#: safely.
PLACEHOLDER_PASSWORDS = frozenset({
    "replace-me", "replace_me", "replaceme", "changeme", "change-me", "change_me",
    "placeholder", "your-password-here", "password", "secret", "todo",
})

#: Shortest password the seed will hash.  This is not a product policy: it is the
#: floor below which a "demonstration password" is not a credential at all.
MIN_DEMO_PASSWORD_LENGTH = 8

#: Reason token → the secret-free sentence that names it.  The token exists so a
#: refusal that describes 29 accounts (see :func:`validate_configuration`) can be
#: assembled without ever carrying a configured value into the message.
_PASSWORD_PROBLEMS = {
    "placeholder": "a placeholder, not a credential",
    "short": f"shorter than {MIN_DEMO_PASSWORD_LENGTH} characters",
}


def _password_problem(value):
    """The token naming why *value* cannot be a demonstration password, or None.

    Pure and value-blind: the reason leaves this function as a token, never as the
    value, so nothing downstream can print a credential by accident.
    """
    if value.strip().lower() in PLACEHOLDER_PASSWORDS:
        return "placeholder"
    if len(value) < MIN_DEMO_PASSWORD_LENGTH:
        return "short"
    return None


def _configured_password(username: str):
    """Return the configured demo password for an account, or None when unset.

    Refuses — with the same loud, secret-free ``SystemExit`` as a missing value — a
    placeholder or a value shorter than :data:`MIN_DEMO_PASSWORD_LENGTH`.  The check
    lives here, in the one place both the create path and the re-hash path read, so
    neither can store a placeholder.
    """
    value = (os.environ.get(f"AMSDP_DEMO_PASSWORD_{username.upper()}")
             or os.environ.get("AMSDP_DEMO_PASSWORD"))
    if value is None or value == "":
        return None
    problem = _password_problem(value)
    if problem == "placeholder":
        sys.exit(
            f"ERROR: the demo password configured for staff account '{username}' "
            "is a placeholder, not a credential.\n"
            "       Set AMSDP_DEMO_PASSWORD (or "
            f"AMSDP_DEMO_PASSWORD_{username.upper()}) in the gitignored .env file "
            "to a real demonstration password.\n"
            "       Nothing was written."
        )
    if problem:
        sys.exit(
            f"ERROR: the demo password configured for staff account '{username}' is "
            f"shorter than {MIN_DEMO_PASSWORD_LENGTH} characters.\n"
            "       Set a real demonstration password in the gitignored .env file "
            "(see .env.example).\n"
            "       Nothing was written."
        )
    return value


def _demo_password(username: str) -> str:
    """Return the configured password for a demo account, or fail loudly."""
    value = _configured_password(username)
    if not value:
        sys.exit(
            f"ERROR: no demo password configured for staff account '{username}'.\n"
            f"       Set AMSDP_DEMO_PASSWORD_{username.upper()} (or a shared\n"
            "       AMSDP_DEMO_PASSWORD) in the gitignored .env file — see\n"
            "       .env.example.  Credentials are never committed."
        )
    return value


def validate_configuration():
    """Resolve every demo credential **before** the seed opens a session.

    Seed-safety correction (D-4).  The credential was previously resolved where it
    was used — inside :func:`_seed_staff`, once per account — so a missing or
    unusable password was discovered half-way through a run that had already
    hashed the earlier accounts and, on a re-seed, committed their refreshed
    hashes one account at a time.  ``.env`` is one file; the right moment to find
    out it is wrong is before anything is opened, written or hashed.

    This function reports **every** unusable account in one refusal rather than the
    first, because an operator repairing a 29-account ``.env`` should not have to
    fix, re-run and discover the next.  It prints account names and reasons only:
    the reason travels as a token from :func:`_password_problem`, so no configured
    value can reach the output.

    :raises SystemExit: when any account has no usable password.  The caller —
    :func:`seed` — has opened no session at that point.
    """
    unusable = []
    for staff in DEMO_STAFF:
        username = staff["username"]
        try:
            _demo_password(username)
        except SystemExit:
            value = (os.environ.get(f"AMSDP_DEMO_PASSWORD_{username.upper()}")
                     or os.environ.get("AMSDP_DEMO_PASSWORD"))
            if not value:
                reason = "no demonstration password is configured"
            else:
                problem = _password_problem(value)
                reason = (_PASSWORD_PROBLEMS[problem] if problem
                          else "the configured value is not usable")
            unusable.append((username, reason))
    if unusable:
        listing = "\n".join(f"       - {name}: {reason}" for name, reason in unusable)
        sys.exit(
            f"ERROR: {len(unusable)} of {len(DEMO_STAFF)} demo account(s) have no "
            "usable demonstration password, so the seed did not start.\n"
            "       Nothing was opened and nothing was written.\n"
            f"{listing}\n"
            "       Set AMSDP_DEMO_PASSWORD in the gitignored .env file — one shared\n"
            "       password for every demo account — and remove any per-account\n"
            "       AMSDP_DEMO_PASSWORD_<USERNAME> override you do not mean to keep.\n"
            "       See .env.example.  Credentials are never committed."
        )
    print(f"  Credentials validated: all {len(DEMO_STAFF)} demo account(s) usable "
          "(checked before any write).")
    return True

DEMO_DOCTORS = [
    {"id": "demo-dr-001", "name": "Dr. Fatima Begum", "mobile": "01711111111",
     "speciality": "Cardiology", "qualification": "MBBS, MD (Cardiology)",
     "registration_number": "BMDC-A-41235", "bmdc_verification_status": "verified",
     "consultation_fee": 1200.0, "specialty_ids": ["demo-sp-card"],
     "branch_id": "demo-br-001", "room_id": "demo-rm-br1-201"},
    {"id": "demo-dr-002", "name": "Dr. Kamal Hossain", "mobile": "01711111112",
     "speciality": "General Medicine", "qualification": "MBBS, FCPS (Medicine)",
     "registration_number": "BMDC-A-38774", "bmdc_verification_status": "verified",
     "consultation_fee": 800.0, "specialty_ids": ["demo-sp-med"],
     "branch_id": "demo-br-001", "room_id": "demo-rm-br1-101"},
    {"id": "demo-dr-003", "name": "Dr. Shahnaz Rahman", "mobile": "01711111113",
     "speciality": "Pediatrics", "qualification": "MBBS, DCH",
     "registration_number": "BMDC-A-45110", "bmdc_verification_status": "verified",
     "consultation_fee": 700.0, "specialty_ids": ["demo-sp-ped"],
     "branch_id": "demo-br-001", "room_id": "demo-rm-br1-202"},
    {"id": "demo-dr-004", "name": "Dr. Anwar Hossain", "mobile": "01711111114",
     "speciality": "Orthopedics", "qualification": "MBBS, MS (Ortho)",
     "registration_number": "BMDC-A-39902", "bmdc_verification_status": "verified",
     "consultation_fee": 1000.0, "specialty_ids": ["demo-sp-ortho"],
     "branch_id": "demo-br-002", "room_id": "demo-rm-br2-201"},
    {"id": "demo-dr-005", "name": "Dr. Salma Khatun", "mobile": "01711111115",
     "speciality": "Gynecology", "qualification": "MBBS, FCPS (OBGYN)",
     "registration_number": "BMDC-A-42661", "bmdc_verification_status": "verified",
     "consultation_fee": 900.0, "specialty_ids": ["demo-sp-gyn"],
     "branch_id": "demo-br-002", "room_id": "demo-rm-br2-102"},
    {"id": "demo-dr-006", "name": "Dr. Mizanur Rahman", "mobile": "01711111116",
     "speciality": "General Medicine", "qualification": "MBBS, MD (Internal Medicine)",
     "registration_number": "BMDC-A-36448", "bmdc_verification_status": "verified",
     "consultation_fee": 800.0, "specialty_ids": ["demo-sp-med"],
     "branch_id": "demo-br-001", "room_id": "demo-rm-br1-102",
     "extra_branch_ids": ["demo-br-002"]},
    {"id": "demo-dr-007", "name": "Dr. Nasrin Akter", "mobile": "01711111117",
     "speciality": "Dermatology", "qualification": "MBBS, DDV",
     "registration_number": "BMDC-A-47015", "bmdc_verification_status": "verified",
     "consultation_fee": 600.0, "specialty_ids": ["demo-sp-derm"],
     "branch_id": "demo-br-001", "room_id": "demo-rm-br1-204"},
    {"id": "demo-dr-008", "name": "Dr. Subrata Kumar Das", "mobile": "01711111118",
     "speciality": "ENT", "qualification": "MBBS, MS (ENT)",
     "registration_number": "BMDC-A-40982", "bmdc_verification_status": "verified",
     "consultation_fee": 700.0, "specialty_ids": ["demo-sp-ent"],
     "branch_id": "demo-br-001", "room_id": "demo-rm-br1-203"},
    {"id": "demo-dr-009", "name": "Dr. Sabrina Chowdhury", "mobile": "01711111119",
     "speciality": "Gynecology", "qualification": "MBBS, FCPS (OBGYN)",
     "registration_number": "BMDC-A-48321", "bmdc_verification_status": "verified",
     "consultation_fee": 900.0, "specialty_ids": ["demo-sp-gyn"],
     "branch_id": "demo-br-001", "room_id": "demo-rm-br1-204"},
    {"id": "demo-dr-010", "name": "Dr. Tanvir Ahmed", "mobile": "01711111120",
     "speciality": "Cardiology", "qualification": "MBBS, D-Card",
     "registration_number": "BMDC-A-43760", "bmdc_verification_status": "pending_verification",
     "consultation_fee": 1000.0, "specialty_ids": ["demo-sp-card"],
     "branch_id": "demo-br-001", "room_id": "demo-rm-br1-201"},
    # --- Uttara Branch (demo-br-003) ------------------------------------------
    {"id": "demo-dr-011", "name": "Dr. Farhana Yasmin", "mobile": "01711111121",
     "speciality": "General Medicine", "qualification": "MBBS, FCPS (Medicine)",
     "registration_number": "BMDC-A-51248", "bmdc_verification_status": "verified",
     "consultation_fee": 800.0, "specialty_ids": ["demo-sp-med"],
     "branch_id": "demo-br-003", "room_id": "demo-rm-br3-101"},
    {"id": "demo-dr-012", "name": "Dr. Rezaul Karim", "mobile": "01711111122",
     "speciality": "Cardiology", "qualification": "MBBS, MD (Cardiology)",
     "registration_number": "BMDC-A-52877", "bmdc_verification_status": "verified",
     "consultation_fee": 1200.0, "specialty_ids": ["demo-sp-card"],
     "branch_id": "demo-br-003", "room_id": "demo-rm-br3-201"},
    # --- Chattogram Branch (demo-br-004) --------------------------------------
    {"id": "demo-dr-013", "name": "Dr. Ayesha Siddika", "mobile": "01711111123",
     "speciality": "Pediatrics", "qualification": "MBBS, DCH",
     "registration_number": "BMDC-A-53901", "bmdc_verification_status": "verified",
     "consultation_fee": 700.0, "specialty_ids": ["demo-sp-ped"],
     "branch_id": "demo-br-004", "room_id": "demo-rm-br4-101"},
    {"id": "demo-dr-014", "name": "Dr. Nurul Absar", "mobile": "01711111124",
     "speciality": "Orthopedics", "qualification": "MBBS, MS (Ortho)",
     "registration_number": "BMDC-A-54662", "bmdc_verification_status": "verified",
     "consultation_fee": 1000.0, "specialty_ids": ["demo-sp-ortho"],
     "branch_id": "demo-br-004", "room_id": "demo-rm-br4-201"},
]


# --- Patients ----------------------------------------------------------------
# **Synthetic Bangladeshi identities.**  Every name below is a fictional person,
# and every mobile number is a *demo value*: it follows the national canonical form
# (``01XXXXXXXXX``, ``common/phone.py``) so the UI, the validators and the token
# slips see realistic data, and it is nobody's contact detail.  The numbers are
# drawn from one sequential block (``018112200xx``) so a reviewer can recognise the
# whole set as demo data at a glance.  They are **not** claimed to be unallocated,
# and nothing in this repository sends an SMS or places a call to any of them.
#
# The set is chosen, not random: men and women, boys and girls (five children aged
# 2–13, because the booking and age rules only look real if a child appears in
# them), older people, the country's main communities — Bengali Muslim, Hindu,
# Buddhist (Barua) and Christian (Gomes) — and addresses across Dhaka, Chattogram,
# Sylhet, Khulna, Rajshahi, Barishal, Rangpur, Mymensingh and several district towns.
# Each patient carries a **date of birth or a reported age, never neither**: the
# product treats them differently (``Patient.age`` is only for a patient who does
# not disclose a DOB), and a row with both empty is a data defect in a demo whose
# job is to look plausible.
DEMO_PATIENTS = [
    {"name": "Md. Abdul Karim", "mobile": "01811220001", "sex": "male", "dob": "1980-04-12", "age": None,
     "address": "House 14, Road 5, Dhanmondi, Dhaka"},
    {"name": "Jamila Begum", "mobile": "01811220002", "sex": "female", "dob": None, "age": 34,
     "address": "Mirpur Section 10, Dhaka"},
    {"name": "Rafiq Hasan", "mobile": "01811220003", "sex": "male", "dob": None, "age": 52,
     "address": "Kazipara, Mirpur, Dhaka"},
    {"name": "Nusrat Jahan", "mobile": "01811220004", "sex": "female", "dob": "1995-11-03", "age": None,
     "address": "Uttara Sector 7, Dhaka"},
    {"name": "Shahidul Islam", "mobile": "01811220005", "sex": "male", "dob": None, "age": 61,
     "address": "Sadar Road, Barishal"},
    {"name": "Rokeya Sultana", "mobile": "01811220006", "sex": "female", "dob": None, "age": 42,
     "address": "Kandirpar, Comilla"},
    {"name": "Tariqul Islam", "mobile": "01811220007", "sex": "male", "dob": None, "age": 36,
     "address": "GEC Circle, Chattogram"},
    {"name": "Farhana Akter", "mobile": "01811220008", "sex": "female", "dob": "2001-02-20", "age": None,
     "address": "Bashundhara R/A, Dhaka"},
    {"name": "Mizanur Rahman", "mobile": "01811220009", "sex": "male", "dob": None, "age": 48,
     "address": "Zindabazar, Sylhet"},
    {"name": "Ayesha Siddiqua", "mobile": "01811220010", "sex": "female", "dob": None, "age": 7,
     "address": "Shantinagar, Dhaka"},
    {"name": "Abdul Mannan", "mobile": "01811220011", "sex": "male", "dob": "1958-06-30", "age": None,
     "address": "Station Road, Jessore"},
    {"name": "Shirin Sultana", "mobile": "01811220012", "sex": "female", "dob": None, "age": 29,
     "address": "Mohakhali DOHS, Dhaka"},
    {"name": "Habibur Rahman", "mobile": "01811220013", "sex": "male", "dob": None, "age": 55,
     "address": "College Road, Rajshahi"},
    {"name": "Mahmuda Khatun", "mobile": "01811220014", "sex": "female", "dob": None, "age": 63,
     "address": "Kakrail, Dhaka"},
    {"name": "Sujon Mia", "mobile": "01811220015", "sex": "male", "dob": "1990-01-18", "age": None,
     "address": "Badda Link Road, Dhaka"},
    {"name": "Parvin Akter", "mobile": "01811220016", "sex": "female", "dob": None, "age": 38,
     "address": "Savar Bazar, Dhaka"},
    {"name": "Kamrul Hasan", "mobile": "01811220017", "sex": "male", "dob": None, "age": 44,
     "address": "Court Road, Mymensingh"},
    {"name": "Ruma Islam", "mobile": "01811220018", "sex": "female", "dob": None, "age": 26,
     "address": "Agrabad, Chattogram"},
    {"name": "Nazrul Islam", "mobile": "01811220019", "sex": "male", "dob": None, "age": 70,
     "address": "Harunabad, Kushtia"},
    {"name": "Taslima Begum", "mobile": "01811220020", "sex": "female", "dob": "1987-09-09", "age": None,
     "address": "Naogaon Sadar, Naogaon"},
    {"name": "Shafiqul Alam", "mobile": "01811220021", "sex": "male", "dob": None, "age": 51,
     "address": "Pahartali, Chattogram"},
    {"name": "Dilara Yeasmin", "mobile": "01811220022", "sex": "female", "dob": None, "age": 33,
     "address": "Brahmanbaria Sadar"},
    {"name": "Enamul Haque", "mobile": "01811220023", "sex": "male", "dob": None, "age": 47,
     "address": "Gulshan 1, Dhaka"},
    {"name": "Sultana Razia", "mobile": "01811220024", "sex": "female", "dob": None, "age": 58,
     "address": "Daudkandi, Comilla"},
    {"name": "Monir Hossain", "mobile": "01811220025", "sex": "male", "dob": "1975-12-01", "age": None,
     "address": "Khalishpur, Khulna"},
    {"name": "Rina Akter", "mobile": "01811220026", "sex": "female", "dob": None, "age": 21,
     "address": "Tejgaon Industrial Area, Dhaka"},
    {"name": "Borhan Uddin", "mobile": "01811220027", "sex": "male", "dob": None, "age": 39,
     "address": "Shibganj, Bogura"},
    {"name": "Nargis Parvin", "mobile": "01811220028", "sex": "female", "dob": None, "age": 45,
     "address": "Madhabdi, Narsingdi"},
    {"name": "Sirajul Haque", "mobile": "01811220029", "sex": "male", "dob": None, "age": 66,
     "address": "Rangpur Sadar"},
    {"name": "Momena Begum", "mobile": "01811220030", "sex": "female", "dob": None, "age": 74,
     "address": "Kotwali, Old Dhaka"},
    # --- Children (a paediatric chamber and age rules need real children) --------
    {"name": "Sayma Akter", "mobile": "01811220031", "sex": "female", "dob": None, "age": 9,
     "address": "Kazipara, Mirpur, Dhaka"},
    {"name": "Ayan Ahmed", "mobile": "01811220032", "sex": "male", "dob": "2019-03-14", "age": None,
     "address": "Uttara Sector 10, Dhaka"},
    {"name": "Tumpa Barua", "mobile": "01811220033", "sex": "female", "dob": None, "age": 6,
     "address": "Pahartali, Chattogram"},
    {"name": "Rifat Hossain", "mobile": "01811220034", "sex": "male", "dob": None, "age": 13,
     "address": "Savar, Dhaka"},
    {"name": "Nabila Islam", "mobile": "01811220035", "sex": "female", "dob": None, "age": 2,
     "address": "Bashundhara R/A, Dhaka"},
    # --- Hindu, Buddhist and Christian Bangladeshi households --------------------
    {"name": "Shuvo Das", "mobile": "01811220036", "sex": "male", "dob": None, "age": 31,
     "address": "Tantibazar, Old Dhaka"},
    {"name": "Anima Rani Das", "mobile": "01811220037", "sex": "female", "dob": None, "age": 54,
     "address": "Kalibari Road, Mymensingh"},
    {"name": "Rakhal Chandra Roy", "mobile": "01811220038", "sex": "male", "dob": None, "age": 69,
     "address": "Natore Sadar, Natore"},
    {"name": "Moushumi Saha", "mobile": "01811220039", "sex": "female", "dob": None, "age": 36,
     "address": "Sadar Ghat, Barishal"},
    {"name": "Peter Gomes", "mobile": "01811220040", "sex": "male", "dob": "1981-08-07", "age": None,
     "address": "Tejgaon, Dhaka"},
    # --- The wider catchment: Chattogram, Sylhet, Rajshahi divisions ------------
    {"name": "Md. Ismail Hossain", "mobile": "01811220041", "sex": "male", "dob": None, "age": 47,
     "address": "Kazir Dewri, Chattogram"},
    {"name": "Nasima Begum", "mobile": "01811220042", "sex": "female", "dob": None, "age": 58,
     "address": "Rayer Bazar, Dhaka"},
    {"name": "Ashraf Ali", "mobile": "01811220043", "sex": "male", "dob": "1953-01-22", "age": None,
     "address": "Sadar Road, Rangpur"},
    {"name": "Shahana Parvin", "mobile": "01811220044", "sex": "female", "dob": None, "age": 24,
     "address": "Badda, Dhaka"},
    {"name": "Sumon Barua", "mobile": "01811220045", "sex": "male", "dob": None, "age": 33,
     "address": "Rangamati Sadar, Rangamati"},
    {"name": "Joya Rani Das", "mobile": "01811220046", "sex": "female", "dob": None, "age": 41,
     "address": "Kalibari, Mymensingh"},
    {"name": "Rehana Begum", "mobile": "01811220047", "sex": "female", "dob": None, "age": 66,
     "address": "Kotwali, Cumilla"},
    {"name": "Arif Mahmud", "mobile": "01811220048", "sex": "male", "dob": None, "age": 19,
     "address": "Uttara Sector 3, Dhaka"},
    # --- More children, because a paediatric chamber must not look empty --------
    {"name": "Nafisa Akter", "mobile": "01811220049", "sex": "female", "dob": None, "age": 11,
     "address": "Mirpur Section 2, Dhaka"},
    {"name": "Tahmid Hasan", "mobile": "01811220050", "sex": "male", "dob": None, "age": 4,
     "address": "Mohammadpur, Dhaka"},
    {"name": "Imran Kabir", "mobile": "01811220059", "sex": "male", "dob": None, "age": 9,
     "address": "Chandgaon, Chattogram"},
    # --- Older patients and the rest of the catchment --------------------------
    {"name": "Abdur Rashid", "mobile": "01811220051", "sex": "male", "dob": None, "age": 63,
     "address": "Shibganj, Chapainawabganj"},
    {"name": "Christina Rozario", "mobile": "01811220052", "sex": "female", "dob": None, "age": 37,
     "address": "Luxmibazar, Dhaka"},
    {"name": "Mamunur Rashid", "mobile": "01811220053", "sex": "male", "dob": None, "age": 29,
     "address": "Feni Sadar, Feni"},
    {"name": "Salma Parvin", "mobile": "01811220054", "sex": "female", "dob": None, "age": 50,
     "address": "Sreepur, Gazipur"},
    {"name": "Jahangir Alam", "mobile": "01811220055", "sex": "male", "dob": None, "age": 45,
     "address": "Satkhira Sadar, Satkhira"},
    {"name": "Kulsum Begum", "mobile": "01811220056", "sex": "female", "dob": None, "age": 80,
     "address": "Bhola Sadar, Bhola"},
    {"name": "Rashed Khan", "mobile": "01811220057", "sex": "male", "dob": None, "age": 26,
     "address": "Narsingdi Sadar, Narsingdi"},
    {"name": "Tania Sultana", "mobile": "01811220058", "sex": "female", "dob": None, "age": 21,
     "address": "Savar, Dhaka"},
    {"name": "Shanta Rani Saha", "mobile": "01811220060", "sex": "female", "dob": None, "age": 22,
     "address": "Kotwali, Rajshahi"},
]


# --- Schedules ---------------------------------------------------------------
# Chambers follow a real Bangladeshi out-patient week: Friday is the weekly
# holiday, so no branch publishes a daytime clinic then — but the **evening
# chamber** (19:00–23:00) does run on Friday at two branches, because that is when
# private practice in Bangladesh is busiest and because a demo must show a live
# board whichever day it is started on.  Saturday is a working day here, not a
# weekend, so it carries clinics too.
#
# Every template names the chamber its sessions use.  ``slot_templates`` holds only
# the product's own fields (``common/slots.normalise_template`` reads those); the
# room is seed-side metadata that becomes ``DoctorBranch.room_id`` and each
# appointment's chamber snapshot.
DEMO_SCHEDULE_TEMPLATES = [
    {"id": "sched-demo-dr-001", "doctor_id": "demo-dr-001", "branch_id": "demo-br-001",
     "room_id": "demo-rm-br1-201", "appointment_model": "time_slot",
     "slot_templates": [
         {"day_of_week": 0, "start_time": "09:00", "end_time": "13:00",
          "slot_duration_minutes": 15, "max_patients": 1},
         {"day_of_week": 2, "start_time": "09:00", "end_time": "13:00",
          "slot_duration_minutes": 15, "max_patients": 1},
     ]},
    {"id": "sched-demo-dr-002", "doctor_id": "demo-dr-002", "branch_id": "demo-br-001",
     "room_id": "demo-rm-br1-101", "appointment_model": "time_slot",
     "slot_templates": [
         # The flagship doctor persona (username ``doctor``): a popular consultant
         # who really does run a daily chamber, including the Friday evening one.
         # It is deliberate — whichever day the demonstration is given, the
         # doctor's own login lands on a live board rather than an empty one.
         {"day_of_week": 0, "start_time": "09:00", "end_time": "13:00",
          "slot_duration_minutes": 15, "max_patients": 1},
         {"day_of_week": 1, "start_time": "14:00", "end_time": "18:00",
          "slot_duration_minutes": 15, "max_patients": 1},
         {"day_of_week": 2, "start_time": "09:00", "end_time": "13:00",
          "slot_duration_minutes": 15, "max_patients": 1},
         {"day_of_week": 3, "start_time": "09:00", "end_time": "13:00",
          "slot_duration_minutes": 15, "max_patients": 1},
         {"day_of_week": 4, "start_time": "19:00", "end_time": "22:00",
          "slot_duration_minutes": 15, "max_patients": 1},
         {"day_of_week": 5, "start_time": "09:00", "end_time": "12:00",
          "slot_duration_minutes": 15, "max_patients": 1},
         {"day_of_week": 6, "start_time": "10:00", "end_time": "13:00",
          "slot_duration_minutes": 15, "max_patients": 1},
     ]},
    {"id": "sched-demo-dr-003", "doctor_id": "demo-dr-003", "branch_id": "demo-br-001",
     "room_id": "demo-rm-br1-202", "appointment_model": "time_slot",
     "slot_templates": [
         {"day_of_week": 0, "start_time": "10:00", "end_time": "14:00",
          "slot_duration_minutes": 15, "max_patients": 1},
         {"day_of_week": 3, "start_time": "10:00", "end_time": "14:00",
          "slot_duration_minutes": 15, "max_patients": 1},
     ]},
    {"id": "sched-demo-dr-004", "doctor_id": "demo-dr-004", "branch_id": "demo-br-002",
     "room_id": "demo-rm-br2-201", "appointment_model": "time_slot",
     "slot_templates": [
         {"day_of_week": 0, "start_time": "09:00", "end_time": "13:00",
          "slot_duration_minutes": 15, "max_patients": 1},
         {"day_of_week": 2, "start_time": "15:00", "end_time": "19:00",
          "slot_duration_minutes": 15, "max_patients": 1},
     ]},
    {"id": "sched-demo-dr-005", "doctor_id": "demo-dr-005", "branch_id": "demo-br-002",
     "room_id": "demo-rm-br2-102", "appointment_model": "time_slot",
     "slot_templates": [
         {"day_of_week": 0, "start_time": "09:00", "end_time": "13:00",
          "slot_duration_minutes": 15, "max_patients": 1},
         {"day_of_week": 1, "start_time": "10:00", "end_time": "13:00",
          "slot_duration_minutes": 15, "max_patients": 1},
     ]},
    # The doctor who works at two branches: the same person, two chambers, two
    # rooms — which is why an appointment's chamber is resolved from its *session*.
    {"id": "sched-demo-dr-006", "doctor_id": "demo-dr-006", "branch_id": "demo-br-001",
     "room_id": "demo-rm-br1-102", "appointment_model": "time_slot",
     "slot_templates": [
         {"day_of_week": 1, "start_time": "17:00", "end_time": "21:00",
          "slot_duration_minutes": 15, "max_patients": 1},
         # 19:00-23:00: the evening window the programme names explicitly.
         {"day_of_week": 5, "start_time": "19:00", "end_time": "23:00",
          "slot_duration_minutes": 15, "max_patients": 2},
     ]},
    {"id": "sched-demo-dr-006-br2", "doctor_id": "demo-dr-006", "branch_id": "demo-br-002",
     "room_id": "demo-rm-br2-101", "appointment_model": "time_slot",
     "slot_templates": [
         {"day_of_week": 0, "start_time": "09:00", "end_time": "13:00",
          "slot_duration_minutes": 15, "max_patients": 1},
     ]},
    {"id": "sched-demo-dr-007", "doctor_id": "demo-dr-007", "branch_id": "demo-br-001",
     "room_id": "demo-rm-br1-204", "appointment_model": "time_slot",
     "slot_templates": [
         {"day_of_week": 1, "start_time": "10:00", "end_time": "13:00",
          "slot_duration_minutes": 15, "max_patients": 1},
         {"day_of_week": 2, "start_time": "10:00", "end_time": "13:00",
          "slot_duration_minutes": 15, "max_patients": 1},
     ]},
    {"id": "sched-demo-dr-008", "doctor_id": "demo-dr-008", "branch_id": "demo-br-001",
     "room_id": "demo-rm-br1-203", "appointment_model": "time_slot",
     "slot_templates": [
         {"day_of_week": 5, "start_time": "10:00", "end_time": "13:00",
          "slot_duration_minutes": 15, "max_patients": 1},
         {"day_of_week": 3, "start_time": "16:00", "end_time": "20:00",
          "slot_duration_minutes": 15, "max_patients": 1},
     ]},
    {"id": "sched-demo-dr-009", "doctor_id": "demo-dr-009", "branch_id": "demo-br-001",
     "room_id": "demo-rm-br1-204", "appointment_model": "time_slot",
     "slot_templates": [
         {"day_of_week": 6, "start_time": "15:00", "end_time": "19:00",
          "slot_duration_minutes": 15, "max_patients": 1},
         {"day_of_week": 1, "start_time": "15:00", "end_time": "19:00",
          "slot_duration_minutes": 15, "max_patients": 1},
     ]},
    {"id": "sched-demo-dr-010", "doctor_id": "demo-dr-010", "branch_id": "demo-br-001",
     "room_id": "demo-rm-br1-102", "appointment_model": "time_slot",
     "slot_templates": [
         {"day_of_week": 0, "start_time": "09:00", "end_time": "12:00",
          "slot_duration_minutes": 15, "max_patients": 1},
         {"day_of_week": 3, "start_time": "09:00", "end_time": "12:00",
          "slot_duration_minutes": 15, "max_patients": 1},
     ]},
    {"id": "sched-demo-dr-011", "doctor_id": "demo-dr-011", "branch_id": "demo-br-003",
     "room_id": "demo-rm-br3-101", "appointment_model": "time_slot",
     "slot_templates": [
         {"day_of_week": 6, "start_time": "09:00", "end_time": "13:00",
          "slot_duration_minutes": 15, "max_patients": 1},
         {"day_of_week": 1, "start_time": "09:00", "end_time": "13:00",
          "slot_duration_minutes": 15, "max_patients": 1},
     ]},
    {"id": "sched-demo-dr-012", "doctor_id": "demo-dr-012", "branch_id": "demo-br-003",
     "room_id": "demo-rm-br3-201", "appointment_model": "time_slot",
     "slot_templates": [
         {"day_of_week": 2, "start_time": "19:00", "end_time": "23:00",
          "slot_duration_minutes": 20, "max_patients": 1},
         {"day_of_week": 5, "start_time": "19:00", "end_time": "23:00",
          "slot_duration_minutes": 20, "max_patients": 1},
         # Friday evening clinic: the weekly holiday still has its evening chamber.
         {"day_of_week": 4, "start_time": "19:00", "end_time": "23:00",
          "slot_duration_minutes": 20, "max_patients": 1},
     ]},
    {"id": "sched-demo-dr-013", "doctor_id": "demo-dr-013", "branch_id": "demo-br-004",
     "room_id": "demo-rm-br4-101", "appointment_model": "time_slot",
     "slot_templates": [
         {"day_of_week": 6, "start_time": "10:00", "end_time": "14:00",
          "slot_duration_minutes": 15, "max_patients": 1},
         {"day_of_week": 2, "start_time": "10:00", "end_time": "14:00",
          "slot_duration_minutes": 15, "max_patients": 1},
         {"day_of_week": 4, "start_time": "16:00", "end_time": "20:00",
          "slot_duration_minutes": 15, "max_patients": 1},
     ]},
    {"id": "sched-demo-dr-014", "doctor_id": "demo-dr-014", "branch_id": "demo-br-004",
     "room_id": "demo-rm-br4-201", "appointment_model": "time_slot",
     "slot_templates": [
         {"day_of_week": 0, "start_time": "16:00", "end_time": "20:00",
          "slot_duration_minutes": 15, "max_patients": 1},
         {"day_of_week": 3, "start_time": "10:00", "end_time": "13:00",
          "slot_duration_minutes": 15, "max_patients": 1},
     ]},
]


# --- Appointment plan --------------------------------------------------------
# The programme's demonstration scenario is **ninety calendar days** of
# appointments across every doctor and branch: 89 past days so the reports and
# dashboards have history, today so the board is live, and a 7-day booking horizon
# so the reception desk always has somewhere to book into.  The window rolls with
# the facility's operational day, so a re-seed never leaves a stale board.
DEMO_HISTORY_DAYS = 89
DEMO_HORIZON_DAYS = 7
DEMO_WINDOW_DAYS = DEMO_HISTORY_DAYS + 1 + DEMO_HORIZON_DAYS      # 97 calendar days

#: How many patients one clinic session on one day may hold: the generator draws a
#: count between these bounds (bounded again by the number of published slots), so
#: an empty chamber and a busy one both appear.
DEMO_SESSION_FILL = (2, 5)

#: Status mix for a day that has already happened: mostly completed visits, with
#: the no-shows and cancellations a front desk genuinely counts.
DEMO_STATUS_MIX_PAST = {"COMPLETED": 78, "NO_SHOW": 12, "CANCELLED": 10}

#: Status mix for the rest of today's appointments, after the ladder below.
DEMO_STATUS_MIX_TODAY = {"CONFIRMED": 30, "BOOKED": 25, "AWAITING_CONFIRMATION": 20,
                         "NO_SHOW": 10, "CANCELLED": 15}

#: Status mix for a future day: nothing has happened yet, so no clinical outcome.
DEMO_STATUS_MIX_FUTURE = {"CONFIRMED": 45, "BOOKED": 30,
                          "AWAITING_CONFIRMATION": 20, "RESCHEDULED": 5}

#: The first four appointments of **every** doctor's day, in the order they happen:
#: one visit finished, one patient in the chair, one patient waiting and one already
#: checked in at the desk.  This is what makes each doctor's own screen show the
#: whole workflow — and each of those four owns a queue entry, so the queue and the
#: appointment never disagree about what happened.
DEMO_TODAY_LADDER = ("COMPLETED", "IN_CONSULTATION", "IN_QUEUE", "CHECKED_IN")

#: The queue status that belongs to each of the ladder's appointment statuses.
QUEUE_STATUS_BY_APPOINTMENT = {
    "COMPLETED": "completed",
    "IN_CONSULTATION": "in_consultation",
    "IN_QUEUE": "waiting",
    "CHECKED_IN": "called",
}

#: Queue states the demonstration must be able to show.  Asserted by the plan
#: tests and reported by the dataset report; ``cancelled`` is an appointment
#: cancelled *after* check-in, which is how a front desk really produces it.
DEMO_QUEUE_STATES_REQUIRED = ("waiting", "called", "skipped", "in_consultation",
                              "completed", "cancelled")

#: Booking channel per status — reception books face to face, the portal and the
#: phone leave different traces in the log.
DEMO_SOURCE_BY_STATUS = {
    "COMPLETED": "reception", "NO_SHOW": "reception", "CANCELLED": "phone",
    "CHECKED_IN": "reception", "IN_CONSULTATION": "reception",
    "IN_QUEUE": "reception", "CONFIRMED": "phone", "BOOKED": "portal",
    "AWAITING_CONFIRMATION": "portal", "RESCHEDULED": "phone",
}


def _minutes(hhmm):
    return int(hhmm[:2]) * 60 + int(hhmm[3:5])


def _schedule_entries(doctor_id=None, branch_id=None):
    """The seed's schedule templates, optionally narrowed to one doctor/branch."""
    return [t for t in DEMO_SCHEDULE_TEMPLATES
            if (doctor_id is None or t["doctor_id"] == doctor_id)
            and (branch_id is None or t["branch_id"] == branch_id)]


def _sessions_on(doctor_id, day):
    """Every clinic session *doctor_id* holds on *day*, in time order.

    Returns ``[{schedule_id, branch_id, room_id, start_time, end_time,
    slot_duration_minutes, max_patients}]``.  The list is empty on a day the doctor
    does not work — and an appointment is **only ever generated for a session that
    exists**, so no booking lands outside published availability.
    """
    sessions = []
    for entry in _schedule_entries(doctor_id=doctor_id):
        for template in entry["slot_templates"]:
            if template["day_of_week"] != day.weekday():
                continue
            sessions.append({
                "schedule_id": entry["id"],
                "branch_id": entry["branch_id"],
                "room_id": entry["room_id"],
                "start_time": template["start_time"],
                "end_time": template["end_time"],
                "slot_duration_minutes": template.get("slot_duration_minutes", 15),
                "max_patients": template.get("max_patients", 1),
            })
    return sorted(sessions, key=lambda s: (s["start_time"], s["branch_id"]))


def _session_slots(session):
    """Published slot start times inside one session (``HH:MM``)."""
    step = session["slot_duration_minutes"]
    return [f"{minute // 60:02d}:{minute % 60:02d}"
            for minute in range(_minutes(session["start_time"]),
                                _minutes(session["end_time"]), step)]


def _slot_times(doctor_id, day):
    """Published slot start times for one doctor on one date (possibly empty)."""
    times = []
    for session in _sessions_on(doctor_id, day):
        times.extend(_session_slots(session))
    return times


def _doctor_room(doctor_id):
    """The doctor's primary chamber."""
    return next(d["room_id"] for d in DEMO_DOCTORS if d["id"] == doctor_id)


def _slot_capacity(doctor_id, day):
    """Seats a slot holds for this doctor on this day (0 when not working)."""
    sessions = _sessions_on(doctor_id, day)
    return max((s["max_patients"] for s in sessions), default=0)


def _day_rng(doctor_id, day, purpose):
    """A deterministic generator for one (doctor, day, purpose).

    Seeded by a *string*, so the draw does not depend on process state, dictionary
    order or the order the caller visits doctors in: the same day generates the
    same board whatever else the seed does, and changing one doctor's draw cannot
    shift another's.
    """
    return random.Random(f"demo-{purpose}:{doctor_id}:{day.isoformat()}")


def _weighted_statuses(rng, mix, count):
    population = list(mix)
    weights = [mix[status] for status in population]
    return rng.choices(population, weights=weights, k=count)

def plan_appointments(today):
    """Build the 97-day board: one dict per appointment, deterministic for a date.

    Every appointment is derived from a *session the doctor actually publishes* on
    that weekday, so nothing is booked outside availability, outside the doctor's
    assigned branch, or into a room the session does not use.  The patient is drawn
    from the demo population by a fixed stride (no patient is in two chambers at
    the same time on the same day), and the five-digit serial is the order of the
    day, which is also the source of the token.
    """
    room_index = {r["id"]: r for r in DEMO_ROOMS}
    floor_index = {f["id"]: f for f in DEMO_FLOORS}
    dept_index = {d["id"]: d for d in DEMO_DEPARTMENTS}
    patients = [p["mobile"] for p in DEMO_PATIENTS]
    plan = []
    #: (date, slot) -> patient indexes already booked at that moment, so one
    #: patient is never in two chambers at the same time — a defect a reviewer
    #: would spot immediately in a "today's board" view.
    taken_at_slot = {}

    for offset in range(-DEMO_HISTORY_DAYS, DEMO_HORIZON_DAYS + 1):
        day = today + timedelta(days=offset)
        for number, doctor in enumerate(DEMO_DOCTORS):
            doctor_id = doctor["id"]
            sessions = _sessions_on(doctor_id, day)
            if not sessions:
                continue

            rng = _day_rng(doctor_id, day, "appt")
            bookings = []
            for session in sessions:
                slots = _session_slots(session)
                if not slots:
                    continue
                low, high = DEMO_SESSION_FILL
                wanted = rng.randint(low, high)
                if offset == 0:
                    # Today is the live board: give every doctor on duty enough
                    # appointments for the workflow (and for the four ladder
                    # states) even in a short chamber.
                    wanted = max(wanted, min(len(slots), 6))
                wanted = min(len(slots), wanted)
                for slot in sorted(rng.sample(slots, wanted)):
                    bookings.append((session, slot))
            if not bookings:
                continue

            if offset < 0:
                statuses = _weighted_statuses(rng, DEMO_STATUS_MIX_PAST, len(bookings))
            elif offset > 0:
                statuses = _weighted_statuses(rng, DEMO_STATUS_MIX_FUTURE, len(bookings))
            else:
                ladder = list(DEMO_TODAY_LADDER)[:len(bookings)]
                rest = len(bookings) - len(ladder)
                extras = _weighted_statuses(rng, DEMO_STATUS_MIX_TODAY, rest) if rest else []
                # Every doctor's own day shows the outcomes a day really produces:
                # a cancellation and a no-show, not only the live states.
                if extras:
                    extras[0] = "CANCELLED"
                if len(extras) > 1:
                    extras[1] = "NO_SHOW"
                statuses = ladder + extras

            # A fixed stride through the patient list, offset per doctor and day:
            # deterministic, varied, and never the same patient twice at once.
            base = number * 5 + day.toordinal()
            for index, ((session, slot), status) in enumerate(zip(bookings, statuses)):
                room = room_index[session["room_id"]]
                serial = index + 1
                taken = taken_at_slot.setdefault((day, slot), set())
                position = (base + index * 11) % len(patients)
                while position in taken:
                    position = (position + 1) % len(patients)
                taken.add(position)
                plan.append({
                    "id": f"demo-appt-{day.isoformat()}-{doctor_id[8:]}-{serial:02d}",
                    "date": day,
                    "doctor_id": doctor_id,
                    "branch_id": session["branch_id"],
                    "schedule_id": session["schedule_id"],
                    "start_time": slot,
                    "serial": serial,
                    "token": token_for(doctor_id, serial,
                                       DEMO_TOKEN_PREFIXES[doctor_id]),
                    "status": status,
                    "booking_source": DEMO_SOURCE_BY_STATUS.get(status, "reception"),
                    "appointment_type": "scheduled",
                    "patient_mobile": patients[position],
                    "room_id": room["id"],
                    "room_name": room["name"],
                    "floor_id": room["floor_id"],
                    "floor_name": floor_index[room["floor_id"]]["name"],
                    "department_id": room["department_id"],
                    "department_name": dept_index[room["department_id"]]["name"],
                })
    return plan


def _last_clinic_day(doctor_id, today):
    """The most recent day (within a week) this doctor held a clinic, or None."""
    for back in range(0, 7):
        day = today - timedelta(days=back)
        if _sessions_on(doctor_id, day):
            return day
    return None


def _queue_rows_for_doctor(doctor_id, today, by_doctor_day):
    """The appointment-backed queue rows one doctor should own.

    On a day the doctor is working, the four ladder appointments (completed /
    in consultation / waiting / called) become queue entries; on any other day the
    doctor's most recent clinic contributes up to three completed visits, so the
    queue report and the doctor's history are never empty.  A queue entry is only
    ever created for an appointment whose status justifies it — a no-show is not
    in the queue, and neither is a cancellation that never checked in.
    """
    day = _last_clinic_day(doctor_id, today)
    if day is None:
        return [], None
    rows = sorted(by_doctor_day.get((doctor_id, day), []),
                  key=lambda a: (a["start_time"], a["serial"]))
    if day == today:
        wanted = [a for a in rows if a["status"] in QUEUE_STATUS_BY_APPOINTMENT][:4]
        statuses = [QUEUE_STATUS_BY_APPOINTMENT[a["status"]] for a in wanted]
    else:
        wanted = [a for a in rows if a["status"] == "COMPLETED"][:3]
        statuses = ["completed"] * len(wanted)
    return [{
        "doctor_id": doctor_id,
        "branch_id": appointment["branch_id"],
        "date": day,
        "status": status,
        "entry_source": "appointment",
        "appointment_id": appointment["id"],
        "patient_mobile": appointment["patient_mobile"],
        "priority_level": 0,
    } for appointment, status in zip(wanted, statuses)], day


def _add_walk_ins(plan, today, patients):
    """Two walk-ins on today's board: one priority flag, never a triage.

    MP-09 / BR §28: the flag records a facility decision (a wheelchair user
    escorted by family) and never a clinical assessment.  The seed writes the
    operational row and its own trail and deliberately fabricates **no** audit
    event — ``audit_events`` records actions people took, and a seeded "action"
    would be a lie.
    """
    on_duty = []
    for entry in plan:
        if entry["date"] == today and entry["doctor_id"] not in on_duty:
            on_duty.append(entry["doctor_id"])
    for index, doctor_id in enumerate(on_duty[:2]):
        used = {entry["patient_mobile"] for entry in plan
                if entry["doctor_id"] == doctor_id}
        mobile = next((m for m in patients if m not in used), None)
        branch_id = next((entry["branch_id"] for entry in plan
                          if entry["doctor_id"] == doctor_id), None)
        if not mobile or not branch_id:
            continue
        walk_in = {"doctor_id": doctor_id, "branch_id": branch_id, "date": today,
                   "status": "called" if index == 0 else "waiting",
                   "entry_source": "walk_in", "appointment_id": None,
                   "patient_mobile": mobile, "priority_level": 0}
        if index == 1:
            walk_in["priority_level"] = 1
            walk_in["priority_reason"] = ("Wheelchair user, escorted by family "
                                          "(facility priority)")
        plan.append(walk_in)
    return plan


def plan_queues(today, appointments=None):
    """Today's live queue for every doctor on duty, plus each doctor's last clinic.

    Every entry belongs to a real appointment unless it is a walk-in, and a walk-in
    is a first-class flow the product supports (BR §25).  The six states the
    demonstration must show are guaranteed rather than hoped for: a ``skipped``
    call comes from a missed turn and a ``cancelled`` entry from an appointment
    cancelled after check-in — exactly how a front desk produces them.

    Positions and tokens are assigned per (doctor, date) in creation order using
    the canonical allocator's formatting, so the seeded queue and the running
    application number the same way.
    """
    appointments = plan_appointments(today) if appointments is None else appointments
    by_doctor_day = {}
    for appointment in appointments:
        by_doctor_day.setdefault(
            (appointment["doctor_id"], appointment["date"]), []).append(appointment)

    plan = []
    for doctor in DEMO_DOCTORS:
        rows, _day = _queue_rows_for_doctor(doctor["id"], today, by_doctor_day)
        plan.extend(rows)
    plan = _add_walk_ins(plan, today, [p["mobile"] for p in DEMO_PATIENTS])

    today_rows = [entry for entry in plan if entry["date"] == today]
    if "skipped" not in {entry["status"] for entry in today_rows}:
        for entry in today_rows:
            if entry["status"] == "called":
                entry["status"] = "skipped"
                entry["skipped_from"] = "called"
                break
    if "cancelled" not in {entry["status"] for entry in plan if entry["date"] == today}:
        cancelled = [a for a in appointments
                     if a["date"] == today and a["status"] == "CANCELLED"]
        if cancelled:
            appointment = cancelled[0]
            plan.append({
                "doctor_id": appointment["doctor_id"],
                "branch_id": appointment["branch_id"],
                "date": today,
                "status": "cancelled",
                "entry_source": "appointment",
                "appointment_id": appointment["id"],
                "patient_mobile": appointment["patient_mobile"],
                "priority_level": 0,
                "cancelled_after_check_in": True,
            })

    counters = {}
    for entry in plan:
        key = (entry["doctor_id"], entry["date"])
        counters[key] = counters.get(key, 0) + 1
        entry["position"] = counters[key]
        entry["serial"] = counters[key]
        entry["token"] = token_for(entry["doctor_id"], counters[key],
                                   DEMO_TOKEN_PREFIXES[entry["doctor_id"]])
    return plan


def seed(with_identity_refresh=False):
    """Write the demo dataset into the configured database.

    **F-2 / approval A-3 — the write path is guarded.**  Until this call existed,
    ``--reset`` was guarded but an ordinary run was not: ``python
    seed/seed_demo.py`` wrote rows into whatever ``AMSDP_DATABASE_URL`` happened
    to name, and the only thing standing between the demo and a mistaken
    ``AMSDP_DATABASE_URL`` was that nobody typed it wrong.  The three-key
    contract now names the database twice (``AMSDP_TEST_TARGET`` must equal the
    resolved DSN) and the mode (``AMSDP_TEST_MODE=seed``), and the check runs
    *before* a session is opened, so a refusal writes nothing at all.

    It is an addition, not a replacement: :func:`reset` keeps
    ``AMSDP_ALLOW_DESTRUCTIVE_SEED`` and its production refusal, and
    ``AMSDP_ENV=production`` still gains no override.  ``TargetRefused``
    propagates (never a skip, never a silent default) and :func:`main` turns it
    into a non-zero exit with the reason in one sentence.

    **Seed safety (D-4) — configuration before the session, one transaction for
    the whole run.**  Two defects are closed here:

    * the demonstration password is validated for **every** account by
      :func:`validate_configuration` *before* ``SessionFactory()``, so a bad
      ``.env`` costs no session, no hash and no write (it used to be discovered
      inside :func:`_seed_staff`, after the earlier accounts were written);
    * the run is one transaction.  :func:`_seed_staff` committed each refreshed
      account individually, so a failure at account 20 left accounts 1–19
      committed — a partly updated dataset.  Every writer now flushes and the
      single ``commit`` below publishes the whole run, with ``--refresh-identity``
      folded into the same transaction when
      *with_identity_refresh* is true.  ``BaseException`` is caught (not just
      ``Exception``) because the credential refusals are ``SystemExit``, which
      would otherwise skip the explicit rollback.
    """
    target = test_safety.require("seed")
    print(f"  Seed target confirmed: {target['target']}")
    # D-4: every credential resolved before a session exists.  A refusal here has
    # opened nothing, hashed nothing and written nothing.
    validate_configuration()
    session = SessionFactory()
    try:
        _seed_org(session)
        _seed_token_numbering(session)
        _seed_branch(session)
        _seed_floors(session)
        _seed_departments(session)
        _seed_rooms(session)
        # MP-35: the demo boards a facility can copy — after the rooms and
        # departments they scope to, before anything reads the queue.
        _seed_displays(session)
        _seed_specialties(session)
        # AMSDP-SYMPTOM-01 — the bilingual catalogue the booking form searches.
        _seed_symptoms(session)
        _seed_doctors(session)
        _seed_staff(session)
        # PO-RBAC-01 / MP-05: every doctor and assistant account needs explicit
        # doctor scope, or its login reaches no queue.
        _seed_staff_doctor_assignments(session)
        _seed_patients(session)
        _seed_schedules(session)
        # Neither writer may run before both plans exist: the appointment plan is
        # pruned against the queue plan, so a stale queue row can never hold a
        # foreign key to an appointment this run is about to remove.
        _seed_operational_week(session)
        # One transaction for the whole run.  The identity refresh is the second
        # half of the same unit of work, not a second commit: a failure in either
        # half must leave the database exactly as it was.
        if with_identity_refresh:
            refresh_identity(session, commit=False)
        session.commit()
        print("Seed complete.")
    except BaseException:
        session.rollback()
        raise
    finally:
        session.close()


def _utf8_console():
    """Let a Windows console print Bangla instead of dying on cp1252.

    The speciality catalogue, the display footers and the branch names contain
    Bangla text.  A cp1252 console raises ``UnicodeEncodeError`` on the first such
    print — which aborted the seed half-way through, *after* rows had been written.
    Reconfiguration is best-effort and changes nothing where stdout is already
    UTF-8 (CI, Docker, a Linux host).
    """
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError, OSError):
            continue


def _seed_org(session):
    org = session.query(Organization).filter(Organization.id == DEMO_ORG["id"]).first()
    if org:
        print("Organization already exists, skipping.")
        return
    org = Organization(**DEMO_ORG)
    session.add(org)
    print("Created organization:", DEMO_ORG["code"])


def _seed_token_numbering(session):
    """Make the demo's per-doctor token prefixes part of the facility's config.

    ``token_for()`` falls back to ``doctor_id[:6]``, which is the same for all
    fourteen demo doctors, so seeded tokens would all read ``T-DEMO-D-001``.  The
    product already supports per-doctor overrides, and this writes them where the
    allocator reads them — the same keys ``allocate_daily_token()`` uses at
    check-in, so a slip printed from the seed and a slip printed later agree.

    Additive and never destructive: an organisation that already carries a
    ``token_numbering`` block keeps it.  If that block makes two doctors share a
    prefix, the seed refuses rather than writing ambiguous tokens.
    """
    org = session.query(Organization).filter(
        Organization.id == DEMO_ORG["id"]).first()
    if org is None:
        return
    config = dict(org.config or {})
    numbering = config.get("token_numbering")
    if numbering is None:
        numbering = DEMO_ORG["config"]["token_numbering"]
        config["token_numbering"] = numbering
        org.config = config
        print("  Token numbering: per-doctor prefixes configured (T-DR001-001 ...)")
    settings = resolve_numbering(numbering)
    collisions = prefix_collisions(DEMO_DOCTOR_IDS, settings)
    if collisions:
        sys.exit(
            "ERROR: this organisation's token numbering gives more than one demo "
            "doctor the same prefix, so demo tokens would be ambiguous:\n"
            f"       {collisions}\n"
            "       Set a per-doctor prefix in organizations.config"
            "['token_numbering']['doctor_prefixes'], or remove the overrides so the "
            "seed can write them.\n"
            "       Nothing was written."
        )


def _seed_branch(session):
    for b in DEMO_BRANCHES:
        config = {"kind": b["kind"]}
        existing = session.query(Branch).filter(Branch.id == b["id"]).first()
        if existing:
            if (existing.config or {}).get("kind") != b["kind"]:
                merged = dict(existing.config or {})
                merged["kind"] = b["kind"]
                existing.config = merged
                print(f"  Branch '{b['name']}' exists — kind recorded as {b['kind']}.")
            else:
                print(f"  Branch '{b['name']}' already exists, skipping.")
            continue
        branch = Branch(organization_id=DEMO_ORG["id"],
            id=b["id"], name=b["name"], code=b["code"],
            address=b.get("address", ""), phone=b.get("phone"), config=config)
        session.add(branch)
        print(f"  Created branch: {b['code']} ({b['kind']})")


def _seed_staff(session):
    branch_ids = {b["id"] for b in DEMO_BRANCHES}
    for s in DEMO_STAFF:
        branch_id = s.get("branch_id", DEMO_BRANCHES[0]["id"])
        existing = session.query(StaffUser).filter(
            StaffUser.username == s["username"]
        ).first()
        if existing:
            changed = False
            # Branch and doctor scope are *configuration* the account cannot work
            # without, so they follow the seed's table — but only while the row is
            # still one of the seed's own (its branch is a demo branch).  A role is
            # never rewritten here: changing a person's role is an administrator
            # decision, not something a re-seed may do behind their back.
            if existing.branch_id != branch_id and existing.branch_id in branch_ids:
                existing.branch_id = branch_id
                changed = True
                print(f"  Staff '{s['username']}': branch set to {branch_id}.")
            if existing.doctor_id != s.get("doctor_id"):
                existing.doctor_id = s.get("doctor_id")
                changed = True
                print(f"  Staff '{s['username']}': doctor scope set to "
                      f"{s.get('doctor_id')}.")
            if existing.role != s["role"]:
                print(f"  Staff '{s['username']}': role is {existing.role!r}, the seed "
                      f"expects {s['role']!r} — left unchanged.")
            # Re-running the seed refreshes the hash from the environment, so a
            # rotated demo password in .env takes effect without touching the DB
            # by hand (the seed stays idempotent: same env → same credential).
            configured = _configured_password(s["username"])
            if configured:
                existing.password_hash = bcrypt.hashpw(
                    configured.encode(),
                    bcrypt.gensalt(rounds=BCRYPT_ROUNDS)).decode()
                changed = True
                print(f"  Staff '{s['username']}' exists — password hash refreshed "
                      "from environment.")
            if changed:
                # Flush, never commit: a re-seed that discovers a problem at
                # account 20 must not leave accounts 1-19 committed.  seed() holds
                # the only commit in the run.
                session.flush()
            else:
                print(f"  Staff '{s['username']}' already exists, skipping.")
            continue
        pw_hash = bcrypt.hashpw(_demo_password(s["username"]).encode(),
                                bcrypt.gensalt(rounds=BCRYPT_ROUNDS)).decode()
        user = StaffUser(
            id=str(uuid.uuid4()),
            organization_id=DEMO_ORG["id"],
            branch_id=branch_id,
            doctor_id=s.get("doctor_id"),
            username=s["username"],
            password_hash=pw_hash,
            display_name=s["display_name"],
            role=s["role"],
            mobile=s.get("mobile"),
            locale=s.get("locale", "bn"),
            status="active",
        )
        session.add(user)
        print(f"  Created staff: {s['username']} ({s['role']} @ {branch_id})")


def _seed_staff_doctor_assignments(session):
    """Give the demo doctor account (and the assistant) explicit doctor scope.

    ``common.auth._load_assigned_doctor_ids`` returns the *active* rows and
    refuses to fall back to the legacy ``staff_users.doctor_id`` column once the
    table exists, so a doctor account with no assignment can reach no doctor's
    queue — the demo path fails closed instead of opening.  Re-running is
    idempotent: an existing row is left alone, a revoked one re-activated.
    """
    for a in DEMO_STAFF_DOCTOR_ASSIGNMENTS:
        user = session.query(StaffUser).filter(
            StaffUser.username == a["username"]).first()
        if not user:
            print(f"  Assignment '{a['username']}': staff row missing, skipping.")
            continue
        doctor = session.query(Doctor).filter(
            Doctor.id == a["doctor_id"],
            Doctor.organization_id == DEMO_ORG["id"]).first()
        if not doctor:
            print(f"  Assignment '{a['username']}': "
                  f"doctor {a['doctor_id']} missing, skipping.")
            continue
        existing = session.query(StaffDoctorAssignment).filter(
            StaffDoctorAssignment.staff_user_id == user.id,
            StaffDoctorAssignment.doctor_id == doctor.id).first()
        if existing:
            if existing.status != "active":
                existing.status = "active"
                print(f"  Assignment {a['username']} → {doctor.id}: re-activated.")
            else:
                print(f"  Assignment {a['username']} → {doctor.id} exists, skipping.")
            continue
        session.add(StaffDoctorAssignment(
            id=f"demo-assign-{a['username']}-{doctor.id}",
            staff_user_id=user.id, doctor_id=doctor.id,
            organization_id=DEMO_ORG["id"], status="active"))
        print(f"  Created assignment: {a['username']} → {doctor.id}")


def _doctor_columns(d):
    """Only real ``doctors`` columns — the rest of the dict is seeding metadata."""
    meta = {"specialty_ids", "branch_id", "extra_branch_ids", "room_id"}
    return {k: v for k, v in d.items() if k not in meta}


def refresh_identity(session, commit=True):
    """Bring an **existing** demo database's descriptive fields up to date.

    Re-running the seed is deliberately ``ensure``-shaped: a row that already exists
    is skipped, so an owner's edit to a demo row is never overwritten behind their
    back.  That leaves one gap: when the seed's own constants improve — a staff
    account that used to be ``"Org Admin"`` now has a person's name, a patient who
    had neither a date of birth nor an age now has one — an already-seeded database
    keeps the old values, and the only fix would be the ``--reset`` of §A-6.

    This function is that fix, and it is **opt-in** (``--refresh-identity``) because
    it overwrites demo rows, which a seed must never do silently.  It:

    * touches only rows the seed can identify by its *own* keys — the six demo
      usernames inside ``demo-org-001``, the ten ``demo-dr-*`` ids, the patients
      whose mobile is one of the seed's own synthetic numbers;
    * writes only *descriptive* fields (names, contacts, locale, demographics, fees);
      never a status, a position, an appointment, an audit row or a credential;
    * prints one line per changed field group and nothing at all when the database
      already matches, so a re-run is visibly idempotent;
    * inserts nothing and deletes nothing.

    *commit* is ``True`` for a standalone refresh (``--refresh-identity`` prints and
    commits on its own).  :func:`seed` passes ``False`` so the refresh joins the
    seed's transaction and a failure in either half rolls back both.
    """
    target = test_safety.require("seed")
    print(f"  Refresh target confirmed: {target['target']}")
    changed = 0

    org = session.query(Organization).filter(
        Organization.id == DEMO_ORG["id"]).first()
    if org:
        delta = {k: v for k, v in DEMO_ORG.items()
                 if k != "id" and getattr(org, k) != v}
        if delta:
            for key, value in delta.items():
                setattr(org, key, value)
            changed += 1
            print(f"  Refreshed organisation: {', '.join(sorted(delta))}")

    for b in DEMO_BRANCHES:
        branch = session.query(Branch).filter(Branch.id == b["id"]).first()
        if not branch:
            continue
        fields = {"name": b["name"], "address": b.get("address", ""),
                  "phone": b.get("phone")}
        delta = {k: v for k, v in fields.items() if getattr(branch, k) != v}
        if not delta:
            continue
        for key, value in delta.items():
            setattr(branch, key, value)
        changed += 1
        print(f"  Refreshed branch {b['code']}: {', '.join(sorted(delta))}")

    for s in DEMO_STAFF:
        user = session.query(StaffUser).filter(
            StaffUser.username == s["username"],
            StaffUser.organization_id == DEMO_ORG["id"]).first()
        if not user:
            continue
        fields = {"display_name": s["display_name"], "locale": s.get("locale", "bn"),
                  "mobile": s.get("mobile")}
        delta = {k: v for k, v in fields.items() if getattr(user, k) != v}
        if not delta:
            continue
        for key, value in delta.items():
            setattr(user, key, value)
        changed += 1
        print(f"  Refreshed staff {s['username']}: {', '.join(sorted(delta))}")

    for d in DEMO_DOCTORS:
        doctor = session.query(Doctor).filter(Doctor.id == d["id"]).first()
        if not doctor:
            continue
        delta = {k: v for k, v in _doctor_columns(d).items()
                 if getattr(doctor, k) != v}
        if not delta:
            continue
        for key, value in delta.items():
            setattr(doctor, key, value)
        changed += 1
        print(f"  Refreshed doctor {d['id']}: {', '.join(sorted(delta))}")

    for p in DEMO_PATIENTS:
        patient = session.query(Patient).filter(
            Patient.organization_id == DEMO_ORG["id"],
            Patient.mobile == p["mobile"]).first()
        if not patient:
            continue
        fields = {"name": p["name"], "sex": p["sex"],
                  "address": p.get("address") or None,
                  "age": p.get("age"), "date_of_birth": p.get("dob") or None}
        delta = {k: v for k, v in fields.items() if getattr(patient, k) != v}
        if not delta:
            continue
        for key, value in delta.items():
            setattr(patient, key, value)
        changed += 1
        print(f"  Refreshed patient {p['mobile']}: {', '.join(sorted(delta))}")

    if commit:
        session.commit()
    print(f"Identity refresh complete: {changed} row(s) updated, none added or removed.")
    return changed


def _seed_doctors(session):
    for d in DEMO_DOCTORS:
        existing = session.query(Doctor).filter(Doctor.id == d["id"]).first()
        if existing:
            print(f"  Doctor '{d['name']}' already exists, skipping.")
        else:
            session.add(Doctor(organization_id=DEMO_ORG["id"], **_doctor_columns(d)))
            print(f"  Created doctor: {d['name']}")

        for specialty_id in d.get("specialty_ids", []):
            link = session.query(DoctorSpecialty).filter(
                DoctorSpecialty.doctor_id == d["id"],
                DoctorSpecialty.specialty_id == specialty_id).first()
            if not link:
                session.add(DoctorSpecialty(doctor_id=d["id"], specialty_id=specialty_id))

        # Exactly one primary branch per doctor (a partial unique index enforces
        # it), plus any additional chambers they sit at.
        assignments = [(d["branch_id"], True)]
        assignments += [(b, False) for b in d.get("extra_branch_ids", [])]
        for branch_id, is_primary in assignments:
            existing_ab = session.query(DoctorBranch).filter(
                DoctorBranch.doctor_id == d["id"],
                DoctorBranch.branch_id == branch_id).first()
            if existing_ab:
                continue
            session.add(DoctorBranch(
                doctor_id=d["id"], branch_id=branch_id,
                room_id=d.get("room_id") if is_primary else None,
                is_primary=is_primary, status="active"))



def _seed_schedules(session):
    for t in DEMO_SCHEDULE_TEMPLATES:
        existing = session.query(Schedule).filter(
            Schedule.doctor_id == t["doctor_id"],
            Schedule.branch_id == t["branch_id"]).first()
        if existing:
            print(f"  Schedule for {t['doctor_id']} @ {t['branch_id']} exists, skipping.")
            continue
        session.add(Schedule(
            id=t["id"],
            doctor_id=t["doctor_id"],
            organization_id=DEMO_ORG["id"],
            branch_id=t["branch_id"],
            appointment_model=t["appointment_model"],
            slot_templates=t["slot_templates"],
            status="active",
        ))
        print(f"  Created schedule: {t['doctor_id']} @ {t['branch_id']}")


def _demo_today(session):
    """The demo facility's operational day (BR §8) — never the server's date.

    ``date.today()`` reads the container's clock, so a re-seed at 01:00 Dhaka
    filed the week and the queue under the previous day (GAP-03/GAP-25, MP-05).
    """
    return operational_today(session, DEMO_ORG["id"])


#: ``created_by`` / ``added_by`` marker on every row this seed writes, so the seed
#: can recognise (and prune only) its own rows: an appointment a receptionist made
#: during a demonstration carries their username and is never touched.
SEED_ACTOR = "demo-seed"


def _queue_entry_id(entry):
    """A stable id for one seeded queue entry: token plus date.

    The token alone is not unique — ``T-DR002-001`` is issued every day — so the
    id carries the date, and a re-run on a later day leaves the earlier day's row
    identifiable as stale rather than overwriting it.
    """
    return f"qe-{entry['token']}-{entry['date'].isoformat()}"


def _delete_appointment_children(session, appointment_ids):
    """Remove the rows a deleted appointment cannot outlive.

    ``tracking_tokens.appointment_id`` and ``appointment_symptoms.appointment_id``
    are ``NOT NULL`` and carry no ``ON DELETE``, so SQLAlchemy cannot null them when
    the parent goes: it issues ``UPDATE ... SET appointment_id=NULL`` and PostgreSQL
    answers ``NotNullViolation``.  Observed on the Ubuntu host (2026-12-03) pruning
    the previous day's seeded appointments, one of which a demonstration login had
    since given a tracking token — the seed aborted, the transaction rolled back and
    nothing was written.

    Both tables hold artifacts *of the appointment itself*, so they are deleted
    before it rather than orphaned.  The filter is by appointment id, and the
    caller only ever passes the seed's own stale rows (``created_by`` marks them),
    so no other tenant and no receptionist-booked appointment is touched.
    """
    for model in (TrackingToken, AppointmentSymptom):
        removed = session.query(model).filter(
            model.appointment_id.in_(appointment_ids)
        ).delete(synchronize_session=False)
        if removed:
            print(f"  {model.__tablename__}: {removed} row(s) removed "
                  "with their appointment.")


def _prune_stale_demo_rows(session, appointments, queues):
    """Remove this seed's own rows that the current plan no longer contains.

    Queue entries go first: they hold a foreign key to appointments, so deleting
    an appointment still referenced by yesterday's queue row would fail. Only rows
    stamped :data:`SEED_ACTOR` are considered, and the audit trail is not touched.
    Appointment-owned rows that cannot be nulled (tracking tokens, symptom records)
    go with their appointment — see :func:`_delete_appointment_children` — but an
    appointment a **demonstration user's** queue entry still references is kept and
    reported rather than deleted.
    """
    wanted_queue = {_queue_entry_id(entry) for entry in queues}
    stale = [row for row in session.query(QueueEntry).filter(
        QueueEntry.organization_id == DEMO_ORG["id"],
        QueueEntry.added_by == SEED_ACTOR).all() if row.id not in wanted_queue]
    for row in stale:
        session.delete(row)
    if stale:
        print(f"  Queue entries: {len(stale)} stale demo row(s) removed.")
        session.flush()

    wanted_appointments = {a["id"] for a in appointments}
    stale = [row for row in session.query(Appointment).filter(
        Appointment.organization_id == DEMO_ORG["id"],
        Appointment.created_by == SEED_ACTOR).all()
        if row.id not in wanted_appointments]
    # An appointment a demonstration user checked in is kept, not pruned: their
    # queue entry holds a foreign key to it, and "the seed prunes only its own
    # rows" means the check-in outranks a tidy week.  Observed on the Ubuntu host
    # (2026-12-03): deleting such an appointment raised ForeignKeyViolation.
    protected = {entry.appointment_id for entry in session.query(QueueEntry).filter(
        QueueEntry.organization_id == DEMO_ORG["id"],
        QueueEntry.appointment_id.isnot(None),
        or_(QueueEntry.added_by.is_(None), QueueEntry.added_by != SEED_ACTOR)).all()}
    kept = [row for row in stale if row.id in protected]
    stale = [row for row in stale if row.id not in protected]
    if kept:
        print(f"  Appointments: {len(kept)} stale demo row(s) kept — a "
              "demonstration queue entry still references them.")
    if stale:
        _delete_appointment_children(session, [row.id for row in stale])
    for row in stale:
        session.delete(row)
    if stale:
        print(f"  Appointments: {len(stale)} stale demo row(s) removed.")
        session.flush()


def _write_appointments(session, appointments):
    """Insert the appointments the plan does not already have. Idempotent."""
    existing = {row_id for (row_id,) in session.query(Appointment.id).filter(
        Appointment.organization_id == DEMO_ORG["id"],
        Appointment.created_by == SEED_ACTOR).all()}
    patients = {patient.mobile: patient.id for patient in session.query(Patient).filter(
        Patient.organization_id == DEMO_ORG["id"]).all()}

    created = 0
    for appointment in appointments:
        if appointment["id"] in existing:
            continue
        patient_id = patients.get(appointment["patient_mobile"])
        if not patient_id:
            print(f"  Appointment {appointment['id']}: patient row missing, skipping.")
            continue
        day = appointment["date"]
        booked_at = f"{(day - timedelta(days=2)).isoformat()}T10:00:00+06:00"
        status_at = f"{day.isoformat()}T{appointment['start_time']}:00+06:00"
        history = [{"from": "", "to": "BOOKED", "at": booked_at}]
        if appointment["status"] != "BOOKED":
            history.append({"from": "BOOKED", "to": appointment["status"],
                            "at": status_at})
        session.add(Appointment(
            id=appointment["id"], organization_id=DEMO_ORG["id"],
            branch_id=appointment["branch_id"], patient_id=patient_id,
            doctor_id=appointment["doctor_id"],
            appointment_date=day, start_time=appointment["start_time"],
            serial_number=appointment["serial"],
            appointment_type=appointment["appointment_type"],
            booking_source=appointment["booking_source"],
            status=appointment["status"], status_history=history,
            token_number=appointment["token"], notes="",
            schedule_id=appointment["schedule_id"],
            room_id=appointment["room_id"], room_name=appointment["room_name"],
            floor_id=appointment["floor_id"], floor_name=appointment["floor_name"],
            department_id=appointment["department_id"],
            department_name=appointment["department_name"],
            created_by=SEED_ACTOR,
        ))
        created += 1
        if created % 500 == 0:
            session.flush()
    session.flush()
    print(f"  Appointments: {created} created, {len(appointments)} in the plan.")


def _write_queue(session, queues, today):
    """Insert today's queue and each doctor's last clinic. Idempotent.

    A queue row is only written for an appointment the database actually holds —
    a walk-in is the sole exception, because the product supports a walk-in
    without a booking (BR §25) and the row says ``entry_source="walk_in"``.
    """
    existing = {row_id for (row_id,) in session.query(QueueEntry.id).filter(
        QueueEntry.organization_id == DEMO_ORG["id"],
        QueueEntry.added_by == SEED_ACTOR).all()}
    patients = {patient.mobile: patient.id for patient in session.query(Patient).filter(
        Patient.organization_id == DEMO_ORG["id"]).all()}
    appointments = {row_id for (row_id,) in session.query(Appointment.id).filter(
        Appointment.organization_id == DEMO_ORG["id"]).all()}

    created = 0
    stamp = str(datetime.now(timezone.utc))
    for entry in queues:
        row_id = _queue_entry_id(entry)
        if row_id in existing:
            continue
        patient_id = patients.get(entry["patient_mobile"])
        if not patient_id:
            print(f"  Queue entry {row_id}: patient row missing, skipping.")
            continue
        if entry["appointment_id"] and entry["appointment_id"] not in appointments:
            print(f"  Queue entry {row_id}: appointment row missing, skipping.")
            continue
        level = int(entry.get("priority_level") or 0)
        priority_history = []
        if level:
            priority_history = [{
                "action": "assign", "level": level,
                "reason": entry.get("priority_reason", ""),
                "actor": SEED_ACTOR, "role": "receptionist",
                "position": entry["position"],
                "previous_position": entry["position"],
                "policy": "flag_only", "at": stamp,
            }]
        session.add(QueueEntry(
            id=row_id, organization_id=DEMO_ORG["id"],
            branch_id=entry["branch_id"], doctor_id=entry["doctor_id"],
            date=entry["date"], position=entry["position"], token=entry["token"],
            patient_id=patient_id, appointment_id=entry["appointment_id"],
            entry_source=entry["entry_source"], status=entry["status"],
            priority_level=level,
            priority_reason=entry.get("priority_reason", "") if level else "",
            priority_set_at=datetime.now(timezone.utc) if level else None,
            priority_set_by=SEED_ACTOR if level else None,
            priority_history=priority_history,
            status_history=[{"from": "", "to": entry["status"], "at": stamp}],
            position_history=[{"position": entry["position"], "at": stamp}],
            added_by=SEED_ACTOR,
        ))
        created += 1
    session.flush()
    _sync_queue_sequences(session, queues)
    print(f"  Queue: {created} created, {len(queues)} in the plan "
          f"(today is {today.isoformat()}).")


def _sync_queue_sequences(session, queues):
    """Point each daily token counter at the highest serial the seed issued.

    ``allocate_daily_token`` reads ``queue_sequences.last_value``; without this row
    the next check-in would issue ``T-DR002-001`` a second time for the same doctor
    and day — the collision SEQ4-TOKEN-P1 exists to prevent.  The counter is only
    ever raised, never lowered, so a re-run that plans fewer entries cannot let an
    already-issued token be issued again.
    """
    highest = {}
    for entry in queues:
        key = (entry["doctor_id"], entry["date"])
        highest[key] = max(highest.get(key, 0), entry["position"])
    for (doctor_id, day), serial in highest.items():
        row = session.query(QueueSequence).filter(
            QueueSequence.doctor_id == doctor_id,
            QueueSequence.date == day).first()
        if row is None:
            session.add(QueueSequence(doctor_id=doctor_id, date=day,
                                      last_value=serial))
        elif row.last_value < serial:
            row.last_value = serial
    session.flush()


def _seed_operational_week(session):
    """Write the appointment window and the queue that belongs to it.

    Both plans are built *before* anything is pruned, so a stale queue row can
    never hold a foreign key to an appointment this run removes.
    """
    today = _demo_today(session)
    appointments = plan_appointments(today)
    queues = plan_queues(today, appointments)
    _prune_stale_demo_rows(session, appointments, queues)
    _write_appointments(session, appointments)
    _write_queue(session, queues, today)



def _seed_patients(session):
    for p in DEMO_PATIENTS:
        mobile = p["mobile"]
        existing = session.query(Patient).filter(
            Patient.organization_id == DEMO_ORG["id"],
            Patient.mobile == mobile,
        ).first()
        if existing:
            print(f"  Patient '{p['name']}' ({mobile}) already exists, skipping.")
            continue
        patient = Patient(
            id=str(uuid.uuid4()),
            organization_id=DEMO_ORG["id"],
            name=p["name"],
            mobile=mobile,
            date_of_birth=p.get("dob") or None,
            age=p.get("age"),
            sex=p["sex"],
            address=p.get("address") or None,
        )
        session.add(patient)
        print(f"  Created patient: {p['name']} ({mobile})")


def _seed_floors(session):
    for f in DEMO_FLOORS:
        if session.query(FacilityFloor).filter(FacilityFloor.id == f["id"]).first():
            print(f"  Floor '{f['name']}' already exists, skipping.")
            continue
        session.add(FacilityFloor(organization_id=DEMO_ORG["id"], status="active", **f))
        print(f"  Created floor: {f['code']} — {f['name']}")


def _seed_departments(session):
    for d in DEMO_DEPARTMENTS:
        if session.query(FacilityDepartment).filter(FacilityDepartment.id == d["id"]).first():
            print(f"  Department '{d['name']}' already exists, skipping.")
            continue
        session.add(FacilityDepartment(organization_id=DEMO_ORG["id"], status="active", **d))
        print(f"  Created department: {d['code']} — {d['name']}")


def _seed_rooms(session):
    for r in DEMO_ROOMS:
        if session.query(FacilityRoom).filter(FacilityRoom.id == r["id"]).first():
            print(f"  Room '{r['name']}' already exists, skipping.")
            continue
        session.add(FacilityRoom(organization_id=DEMO_ORG["id"], status="active", **r))
        print(f"  Created room: {r['code']} — {r['name']}")


def _seed_displays(session):
    """Two configured public display boards for the demo branch (MP-35).

    Idempotent and never destructive: an existing board is left exactly as the
    facility configured it, because re-running the seed must not silently undo an
    administrator's language or field choices.  ``organization_id`` comes from
    the demo organisation, never from the row, so a copied row cannot describe
    another tenant's branch.
    """
    for d in DEMO_DISPLAYS:
        existing = session.query(QueueDisplay).filter(
            QueueDisplay.id == d["id"]).first()
        if existing:
            print(f"  Display '{d['code']}' already exists, skipping.")
            continue
        session.add(QueueDisplay(
            organization_id=DEMO_ORG["id"],
            status="active",
            **d,
        ))
        print(f"  Created display: {d['code']} — {d['name']}")


def _seed_specialties(session):
    for s in DEMO_SPECIALTIES:
        existing = session.query(Specialty).filter(
            Specialty.organization_id == DEMO_ORG["id"],
            Specialty.code == s["code"]).first()
        if existing:
            print(f"  Speciality '{s['code']}' already exists, skipping.")
            continue
        session.add(Specialty(organization_id=DEMO_ORG["id"], status="active", **s))
        print(f"  Created speciality: {s['name_en']} / {s['name_bn']}")


def _seed_symptoms(session):
    """Seed the bilingual symptom catalogue (AMSDP-SYMPTOM-01).

    Upsert by ``(organization, code)``: a re-run refreshes the wording of an
    existing entry instead of duplicating it, so editing ``symptom_catalogue.py``
    and re-running the seed is the supported way to change the demo wording.
    Nothing here is clinical advice — see the module docstring of
    ``seed/symptom_catalogue.py`` for the source and review status rules.
    """
    created = 0
    for row in demo_symptom_rows(DEMO_ORG["id"]):
        existing = session.query(SymptomCatalog).filter(
            SymptomCatalog.organization_id == DEMO_ORG["id"],
            SymptomCatalog.code == row["code"]).first()
        if existing:
            existing.name_en = row["name_en"]
            existing.name_bn = row["name_bn"]
            existing.synonyms_en = row["synonyms_en"]
            existing.synonyms_bn = row["synonyms_bn"]
            existing.category = row["category"]
            existing.specialty_hints = row["specialty_hints"]
            existing.sort_order = row["sort_order"]
            existing.source = row["source"]
            existing.review_status = row["review_status"]
            continue
        session.add(SymptomCatalog(**row))
        created += 1
    print(f"  Symptom catalogue: {created} created, "
          f"{len(DEMO_SYMPTOMS)} in the curated list")


#: Tables cleared by ``--reset``, children first.  ``audit_events`` and
#: ``alembic_version`` are deliberately absent: the audit trail is append-only
#: (``.clinerules`` §3) and the migration head must survive the reset.
RESET_ORDER = [
    "notifications", "tracking_tokens", "queue_sequences", "queue_entries",
    # Public boards scope to a branch/department/room, so they must go before the
    # facility tree they point at (MP-35).
    "queue_display_doctors", "queue_displays",
    # Recorded symptoms and claimed seats are children of the appointment
    # (AMSDP-SYMPTOM-01, owner decision Q2).
    "appointment_symptoms", "slot_allocations", "appointments",
    "schedule_sessions", "schedules", "doctor_specialties",
    "doctor_branches", "login_attempts", "patients",
    # MP-05: an assignment references both a staff row and a doctor row, so it
    # must go before either parent or the reset fails on the foreign key.  A
    # capability grant references a staff row for the same reason.
    "staff_doctor_assignments", "staff_capability_grants", "staff_users", "doctors",
    "facility_rooms", "facility_departments", "facility_floors",
    "specialties", "symptom_catalog",
]

#: ``audit_events`` holds a NO ACTION foreign key to ``organizations`` and
#: ``branches``, and the trail is append-only.  Those two tables therefore can
#: only be cleared for rows the trail does not mention: an organisation that has
#: ever produced an audit record stays in the database as an audit-only husk, and
#: the reset reports how many it had to keep.
AUDIT_GUARDED = [
    ("branches", "branch_id"),
    ("organizations", "organization_id"),
]


def reset(session):
    """Delete operational rows so the seed starts from an empty database."""
    from sqlalchemy import text
    if os.environ.get("AMSDP_ENV", "").lower() == "production":
        sys.exit("ERROR: --reset refuses to run with AMSDP_ENV=production.")
    if os.environ.get("AMSDP_ALLOW_DESTRUCTIVE_SEED") != "1":
        sys.exit(
            "ERROR: --reset deletes every operational row in the target database.\n"
            "       Re-run with AMSDP_ALLOW_DESTRUCTIVE_SEED=1 to confirm.\n"
            "       The append-only audit trail (audit_events) is never touched."
        )
    # F-2 / approval A-3: the flag above says *what* may be deleted, never
    # *where* — it is one copy-pasteable sentence with no target in it.  The
    # guard below is the target confirmation, and it is an addition, not a
    # replacement: the production refusal and the flag above both stay (plan
    # §5.5).  On refusal nothing has been deleted yet, because this line runs
    # before the first DELETE.
    try:
        resolved = test_safety.require("reset")
    except test_safety.TargetRefused as error:
        sys.exit(
            "ERROR: --reset refused by the test-safety guard.\n"
            f"       {error}\n"
            "       Nothing was deleted. See .env.example for the three keys."
        )
    print(f"  Reset target confirmed: {resolved['target']}")
    # D-PICK-2: the keys compare strings; this asks the connection itself, on the
    # session that is about to DELETE, before the first DELETE is issued.
    try:
        test_safety.verify_session_identity(session, resolved)
    except test_safety.TargetRefused as error:
        sys.exit(
            "ERROR: --reset refused: the connection is not the confirmed target.\n"
            f"       {error}\n"
            "       Nothing was deleted."
        )
    for table in RESET_ORDER:
        deleted = session.execute(text(f"DELETE FROM {table}")).rowcount
        print(f"  Cleared {table}: {deleted} row(s)")
    for table, column in AUDIT_GUARDED:
        deleted = session.execute(text(
            f"DELETE FROM {table} t WHERE NOT EXISTS ("
            f"SELECT 1 FROM audit_events a WHERE a.{column} = t.id)")).rowcount
        kept = session.execute(text(
            f"SELECT count(*) FROM {table}")).scalar()
        print(f"  Cleared {table}: {deleted} row(s); kept {kept} with audit history")
    session.commit()
    print("Reset complete (audit_events preserved).")



def main(argv=None):
    parser = argparse.ArgumentParser(description="Seed the AMSDP demo dataset.")
    parser.add_argument("--reset", action="store_true",
                        help="delete existing operational data first (development only)")
    parser.add_argument("--refresh-identity", action="store_true",
                        help="bring an existing demo database's names, contacts and "
                             "demographics up to date with the seed's own constants "
                             "(opt-in: it overwrites demo rows; adds and deletes nothing)")
    parser.add_argument("--report", action="store_true",
                        help="read the target database and print the demo dataset "
                             "report (counts, per-branch and per-doctor coverage, "
                             "duplicate and referential-integrity checks); writes "
                             "nothing and requires no test-safety keys")
    args = parser.parse_args(argv)
    _utf8_console()

    if args.report:
        from seed.demo_dataset_report import print_report
        session = SessionFactory()
        try:
            return print_report(session)
        finally:
            session.close()

    if args.reset:
        session = SessionFactory()
        try:
            reset(session)
        finally:
            session.close()

    try:
        # Seed and --refresh-identity share one transaction (see seed()): a failure
        # in either half leaves the database as it was, and a bad credential
        # configuration is refused before a session is opened.
        seed(with_identity_refresh=args.refresh_identity)
    except test_safety.TargetRefused as error:
        # F-2: a refusal is an error, never a skip and never a warning that a
        # later step ignores.  Nothing has been written when this prints.
        sys.exit(
            "ERROR: seed refused by the test-safety guard.\n"
            f"       {error}\n"
            "       Nothing was written. See .env.example for the three keys."
        )

    print("\nDemo accounts (passwords come from .env — never from this script):")
    print("  Login URL: http://localhost:3100/")
    print(f"  {len(DEMO_STAFF)} accounts across {len(DEMO_BRANCHES)} branches "
          f"({len(DEMO_DOCTORS)} doctor logins)")
    for s in DEMO_STAFF:
        print(f"    {s['role']:13s} {s['username']:22s} {s.get('branch_id', ''):13s} "
              f"{s.get('doctor_id', '')}")
    print("  Password source: AMSDP_DEMO_PASSWORD (one shared demonstration "
          "password) or AMSDP_DEMO_PASSWORD_<USERNAME> — see .env.example")


if __name__ == "__main__":
    main()

