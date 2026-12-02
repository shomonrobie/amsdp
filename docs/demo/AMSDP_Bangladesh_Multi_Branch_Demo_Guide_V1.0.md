# AMSDP — Bangladesh Multi-Branch Demo Guide (V1.0)

| | |
|---|---|
| **Version** | 1.0 |
| **Date** | 2026-12-02 |
| **Status** | Implemented and tested on an isolated SQLite scratch database; **not deployed** — the live refresh is a separate, owner-approved step |
| **Owner** | Product Owner |
| **Scope** | The demonstration dataset written by `backend/seed/seed_demo.py` and everything a presenter needs to run the demo from it |
| **Evidence** | `docs/implementation/AMSDP_Multi_Branch_Demo_Dataset_Implementation_Report_V1.0.md`; register §66; Docs Index Revision 107 |
| **Refresh plan** | `docs/deployment/AMSDP_Demo_Data_Refresh_and_Deployment_Plan_V1.0.md` |

This guide is the operator's document. It names every organisation, branch, role,
account, doctor, schedule and data count the seed creates, what each account is for,
how to obtain the one demonstration password **without** any password appearing in
this file, how to run the demo role by role, how to re-run the seed safely, and what
the dataset deliberately does not do.

> **No credential appears in this document.** Usernames are listed because a
> presenter must know whom to sign in as; the password is read from the gitignored
> `.env` file (see §5) and is never written to Git, to a report or to a log.

---

## 1. Organisation and headquarters

One organisation, `demo-org-001` — **Uposhak Hospital** (code `UPH-001`), a fictional
private hospital group:

| Field | Value |
|---|---|
| Legal/display name | Uposhak Hospital |
| Code | `UPH-001` |
| Time zone | `Asia/Dhaka` (every operational date is the facility's day, never UTC) |
| Default locale | Bangla (`bn`) |
| Facility type | hospital |
| Registered address | House 12, Road 113, Gulshan 2, Dhaka 1212 |
| Head office branch | `demo-br-hq` — “Head Office — Gulshan” |
| Operating branches | 4 (`demo-br-001` … `demo-br-004`) |

The head office is a **branch record marked `kind: headquarters`** in
`branches.config`, and it holds no chambers, no doctors and no appointments: it is
the administrative address the organisation is registered at, which is what a
Bangladeshi hospital group's head office is. The product has no `is_headquarters`
column and this guide does not pretend otherwise; the marker lives in the JSON config
so reports and this document can identify it without a schema change.

Organisation-wide administration and oversight are carried by the **role matrix**,
not by the head-office branch: `super_admin` and `org_admin` are organisation-wide
(`common.auth.AuthContext.is_org_admin`), so those accounts oversee every branch
wherever their own `branch_id` points. Head-office staff are therefore given
`org_admin`, the only org-wide administrative role that exists (see §12.1).

---

## 2. Branches and addresses

| Branch id | Name | Code | Address | Phone | Kind | Chambers | Doctors |
|---|---|---|---|---|---|---|---|
| `demo-br-hq` | Head Office — Gulshan | `BR-UPH-HQ` | House 12, Road 113, Gulshan 2, Dhaka 1212 | +880-2-55667800 | headquarters | none | 0 |
| `demo-br-001` | Main Branch | `BR-UPH-001` | House 12, Road 113, Gulshan 2, Dhaka 1212 | +880-2-55667801 | branch | 8 | 8 |
| `demo-br-002` | Dhanmondi Branch | `BR-UPH-002` | House 45, Road 27 (Old), Dhanmondi, Dhaka 1209 | +880-2-55667802 | branch | 3 | 3 |
| `demo-br-003` | Uttara Branch | `BR-UPH-003` | Plot 21, Road 7, Sector 4, Uttara, Dhaka 1230 | +880-2-55667803 | branch | 3 | 2 |
| `demo-br-004` | Chattogram Branch | `BR-UPH-004` | 104 Agrabad Commercial Area, Agrabad, Chattogram 4100 | +880-31-2556784 | branch | 2 | 2 |

* The **Main Branch** is the flagship in Gulshan; the head office sits at the same
  address because that is where the group is registered.
* Departments: 13 across the four operating branches (Cardiology, General Medicine,
  Pediatrics, Orthopedics, Gynecology & Obstetrics, Dermatology, Diagnostics).
* Floors: 8. Rooms: 16 consultation and diagnostic chambers, each belonging to one
  floor and one department — the facility tree the booking screen resolves a chamber
  from.
* Public queue displays: 3 configured boards (`cardio` Bangla department board and
  `main-hall` English branch board at Main; `br2-lounge` Bangla branch board at
  Dhanmondi), so a demonstration can show that a board is *branch configuration*.

---

## 3. Roles and what each one is for

The role matrix is `common.permissions.PERMISSIONS`; nothing here invents a
capability. The seeded accounts exist to demonstrate the journeys each role owns.

| Role | Accounts | What the role can demonstrate |
|---|---|---|
| `super_admin` | 1 (head office) | Platform administration, organisation read/manage, staff and audit, every clinic namespace |
| `org_admin` | 2 (head office) | Organisation-wide oversight: branches, facility, staff, patients, doctors, schedules, appointments, queue, audit — **every branch** |
| `branch_admin` | 4 (one per operating branch) | Branch-scoped administration of its own branch. Reaching another branch answers a non-disclosing **404** |
| `receptionist` | 4 (one per operating branch) | Patient registration/search, appointment create/read/modify/check-in, unscheduled acceptance with a reason, queue view/reorder/check-in/manage/recover |
| `assistant` | 4 (one per operating branch) | The assigned doctor's workflow: patient search, appointment read, check-in, queue view — nothing outside that assignment (fails closed) |
| `doctor` | 14 (one per doctor) | Own appointments, own patient list, own queue, consult, own walk-in registration/check-in, missed-turn recovery — never another doctor's records |
| *(patient)* | none | Patient access is the secure tracking-token flow (QR), not a login. The seed creates no patient account at all |

There is **no nurse role** in the matrix, and none is invented: an assistant is the
canonical role that checks patients in and reads what the receptionist recorded
(see §12.2).

---

## 4. Demo logins (usernames only)

29 accounts. Every one is `status = active` and can authenticate; every one holds a
bcrypt hash of the single demonstration password from §5. The six historical demo
usernames (`admin`, `org_admin`, `br_admin`, `receptionist`, `doctor`, `assistant`)
are preserved with their roles so existing documentation and muscle memory still
work.

### 4.1 Head office — organisation-wide

| Username | Role | Branch | Doctor scope | Persona |
|---|---|---|---|---|
| `admin` | `super_admin` | `demo-br-hq` | — | Md. Shafiqur Rahman, platform administrator |
| `org_admin` | `org_admin` | `demo-br-hq` | — | Nusrat Jahan Chowdhury, organisation administrator |
| `hq_admin` | `org_admin` | `demo-br-hq` | — | Farhana Rashid, head of hospital operations |

### 4.2 Main Branch (Gulshan) — `demo-br-001`

| Username | Role | Doctor scope | Persona |
|---|---|---|---|
| `br_admin` | `branch_admin` | — | Md. Tanvir Hasan |
| `receptionist` | `receptionist` | — | Sabina Akter |
| `assistant` | `assistant` | `demo-dr-002` | Rakibul Islam |
| `dr_fatima` | `doctor` | `demo-dr-001` | Dr. Fatima Begum |
| `doctor` | `doctor` | `demo-dr-002` | Dr. Kamal Hossain — **the flagship doctor persona** |
| `dr_shahnaz` | `doctor` | `demo-dr-003` | Dr. Shahnaz Rahman |
| `dr_mizanur` | `doctor` | `demo-dr-006` | Dr. Mizanur Rahman (works two branches) |
| `dr_nasrin` | `doctor` | `demo-dr-007` | Dr. Nasrin Akter |
| `dr_subrata` | `doctor` | `demo-dr-008` | Dr. Subrata Kumar Das |
| `dr_sabrina` | `doctor` | `demo-dr-009` | Dr. Sabrina Chowdhury |
| `dr_tanvir` | `doctor` | `demo-dr-010` | Dr. Tanvir Ahmed (BMDC *pending verification*) |

### 4.3 Dhanmondi Branch — `demo-br-002`

| Username | Role | Doctor scope | Persona |
|---|---|---|---|
| `dhanmondi_admin` | `branch_admin` | — | Shahidul Alam |
| `dhanmondi_reception` | `receptionist` | — | Ayesha Siddika |
| `dhanmondi_assistant` | `assistant` | `demo-dr-004` | Md. Jashim Uddin |
| `dr_anwar` | `doctor` | `demo-dr-004` | Dr. Anwar Hossain |
| `dr_salma` | `doctor` | `demo-dr-005` | Dr. Salma Khatun |

### 4.4 Uttara Branch — `demo-br-003`

| Username | Role | Doctor scope | Persona |
|---|---|---|---|
| `uttara_admin` | `branch_admin` | — | Kazi Nazrul Islam |
| `uttara_reception` | `receptionist` | — | Sumaiya Islam |
| `uttara_assistant` | `assistant` | `demo-dr-011` | Tanjina Akter |
| `dr_farhana` | `doctor` | `demo-dr-011` | Dr. Farhana Yasmin |
| `dr_rezaul` | `doctor` | `demo-dr-012` | Dr. Rezaul Karim |

### 4.5 Chattogram Branch — `demo-br-004`

| Username | Role | Doctor scope | Persona |
|---|---|---|---|
| `chattogram_admin` | `branch_admin` | — | A.K.M. Rafiqul Islam |
| `chattogram_reception` | `receptionist` | — | Moushumi Chowdhury |
| `chattogram_assistant` | `assistant` | `demo-dr-013` | Md. Imran Hossain |
| `dr_ayesha` | `doctor` | `demo-dr-013` | Dr. Ayesha Siddika |
| `dr_absar` | `doctor` | `demo-dr-014` | Dr. Nurul Absar |

**Scope rules the accounts obey**

* Every account belongs to `demo-org-001`; a login from another organisation is
  impossible because none exists in this dataset.
* `branch_admin`, `receptionist`, `assistant` and `doctor` are **branch-scoped** by
  `common.auth.branch_accessible`: reaching another branch answers **404**, never
  403, and never reveals that the branch exists.
* `assistant` and `doctor` are **doctor-scoped** by `staff_doctor_assignments` (one
  active row each). An actor with no assignment reaches no doctor's queue — the demo
  path fails closed, as the product requires.
* `org_admin`/`super_admin` act on any branch of the tenant; that is what makes the
  head-office oversight story demonstrable.

---

## 5. The demonstration password — where it lives and how to set it

One password signs in **every** seeded account. It is never written in this
repository, in this guide, in a report or in a log.

| Question | Answer |
|---|---|
| Where is it configured? | The gitignored `.env` file at the repository root, key `AMSDP_DEMO_PASSWORD` |
| Is there a per-account override? | Yes, optionally: `AMSDP_DEMO_PASSWORD_<USERNAME>` (upper case, e.g. `AMSDP_DEMO_PASSWORD_DR_FATIMA`) takes precedence over the shared value. The demo needs none |
| How does the seed use it? | It hashes the value with bcrypt for each account. On a re-run it re-hashes every account from the environment, which is how a rotation takes effect |
| What if it is missing? | For a **new** account the seed aborts (and aborts the run) as soon as it reaches that account — which is *after* the session is open and after existing accounts have already been committed one by one. Nothing is half-created, but a run that stops there has already refreshed the six pre-existing accounts' password hashes and branch/doctor scope. **Set the key before running**, do not rely on the abort to be a no-op. `.clinerules` and §11 of the refresh plan record the corrected reading; the earlier "before opening a session" claim was wrong |
| What if it is a placeholder? | `replace-me`, `changeme`, `password`, `secret` and similar are refused, as is anything shorter than 8 characters. `.env.example` ships `replace-me` precisely so a forgotten edit is loud rather than silent |
| How do I rotate it? | Change the value in `.env`, re-run the seed (§11). Every account is re-hashed in that one run — the rotation is all-or-nothing by design |
| How do I prove it works before a demo? | `_tools/verify_demo_login.sh` signs in every account through the same endpoint the browser uses and prints OK/FAIL with role and HTTP status (never the password or the token) |

```bash
# One-time set-up on the host that runs the demo (never committed):
cp .env.example .env          # if .env does not exist yet
# edit .env and set AMSDP_DEMO_PASSWORD to the demonstration password
```

`.env` is gitignored, and `.clinerules` §3 forbids quoting a secret into a report, a
log or a commit message. The value is obtained from `.env`, on the host, by the
person giving the demo.

---

## 6. Doctors, specialities and branch assignments

14 doctors. Every registration number is a fictional `BMDC-A-` demo value — no claim
of a verified registration is made for any of them, and `demo-dr-010` is deliberately
`pending_verification` so the verification workflow has a case to show.

| Doctor id | Name | Speciality | Qualification | Fee (BDT) | Primary branch | Second branch | Login |
|---|---|---|---|---|---|---|---|
| `demo-dr-001` | Dr. Fatima Begum | Cardiology | MBBS, MD (Cardiology) | 1 200 | `demo-br-001` | — | `dr_fatima` |
| `demo-dr-002` | Dr. Kamal Hossain | General Medicine | MBBS, FCPS (Medicine) | 800 | `demo-br-001` | — | `doctor` |
| `demo-dr-003` | Dr. Shahnaz Rahman | Pediatrics | MBBS, DCH | 700 | `demo-br-001` | — | `dr_shahnaz` |
| `demo-dr-004` | Dr. Anwar Hossain | Orthopedics | MBBS, MS (Ortho) | 1 000 | `demo-br-002` | — | `dr_anwar` |
| `demo-dr-005` | Dr. Salma Khatun | Gynecology | MBBS, FCPS (OBGYN) | 900 | `demo-br-002` | — | `dr_salma` |
| `demo-dr-006` | Dr. Mizanur Rahman | General Medicine | MBBS, MD (Internal Medicine) | 800 | `demo-br-001` | `demo-br-002` | `dr_mizanur` |
| `demo-dr-007` | Dr. Nasrin Akter | Dermatology | MBBS, DDV | 600 | `demo-br-001` | — | `dr_nasrin` |
| `demo-dr-008` | Dr. Subrata Kumar Das | ENT | MBBS, MS (ENT) | 700 | `demo-br-001` | — | `dr_subrata` |
| `demo-dr-009` | Dr. Sabrina Chowdhury | Gynecology | MBBS, FCPS (OBGYN) | 900 | `demo-br-001` | — | `dr_sabrina` |
| `demo-dr-010` | Dr. Tanvir Ahmed | Cardiology | MBBS, D-Card | 1 000 | `demo-br-001` | — | `dr_tanvir` |
| `demo-dr-011` | Dr. Farhana Yasmin | General Medicine | MBBS, FCPS (Medicine) | 800 | `demo-br-003` | — | `dr_farhana` |
| `demo-dr-012` | Dr. Rezaul Karim | Cardiology | MBBS, MD (Cardiology) | 1 200 | `demo-br-003` | — | `dr_rezaul` |
| `demo-dr-013` | Dr. Ayesha Siddika | Pediatrics | MBBS, DCH | 700 | `demo-br-004` | — | `dr_ayesha` |
| `demo-dr-014` | Dr. Nurul Absar | Orthopedics | MBBS, MS (Ortho) | 1 000 | `demo-br-004` | — | `dr_absar` |

Every doctor has exactly **one primary branch** (`doctor_branches.is_primary`, a
partial unique index in PostgreSQL) and a chamber (`room_id`) there. `demo-dr-006`
holds a second branch assignment and a second chamber, which is what proves an
appointment's chamber is resolved from the **session**, not from the doctor.

---

## 7. Clinic schedules

Weekday numbers are the product's convention: `0` Monday … `6` Sunday. Friday is the
national weekly holiday, so no branch publishes a *daytime* clinic then — the evening
chamber still runs, because that is when private practice in Bangladesh is busiest,
and because a demo must show a live board on a Friday.

| Doctor | Branch | Sessions |
|---|---|---|
| `demo-dr-001` | `demo-br-001` | Mon 09:00–13:00, Wed 09:00–13:00 |
| `demo-dr-002` (flagship) | `demo-br-001` | Mon 09:00–13:00, Tue 14:00–18:00, Wed 09:00–13:00, Thu 09:00–13:00, **Fri 19:00–22:00**, Sat 09:00–12:00, Sun 10:00–13:00 |
| `demo-dr-003` | `demo-br-001` | Mon 10:00–14:00, Thu 10:00–14:00 |
| `demo-dr-004` | `demo-br-002` | Mon 09:00–13:00, Wed 15:00–19:00 |
| `demo-dr-005` | `demo-br-002` | Mon 09:00–13:00, Tue 10:00–13:00 |
| `demo-dr-006` | `demo-br-001` | Tue 17:00–21:00, **Sat 19:00–23:00** (20-minute slots, capacity 2) |
| `demo-dr-006` | `demo-br-002` | Mon 09:00–13:00 |
| `demo-dr-007` | `demo-br-001` | Tue 10:00–13:00, Wed 10:00–13:00 |
| `demo-dr-008` | `demo-br-001` | Thu 16:00–20:00, Sat 10:00–13:00 |
| `demo-dr-009` | `demo-br-001` | Sun 15:00–19:00, Tue 15:00–19:00 |
| `demo-dr-010` | `demo-br-001` | Mon 09:00–12:00, Thu 09:00–12:00 |
| `demo-dr-011` | `demo-br-003` | Sun 09:00–13:00, Tue 09:00–13:00 |
| `demo-dr-012` | `demo-br-003` | **Wed, Fri and Sat 19:00–23:00** |
| `demo-dr-013` | `demo-br-004` | Sun 10:00–14:00, Wed 10:00–14:00, **Fri 16:00–20:00** |
| `demo-dr-014` | `demo-br-004` | Mon 16:00–20:00, Thu 10:00–13:00 |

* Morning/afternoon/evening mixes are all present, including the programme's exact
  **19:00–23:00** evening window (`demo-dr-006`, `demo-dr-012`).
* The flagship `doctor` persona keeps a chamber every day of the week, so whichever
  day the demo is given, that login lands on a live board instead of an empty one.
* No room and no doctor holds two overlapping sessions on the same weekday, and every
  doctor's every session has a chamber and a department —
  `tests/test_demo_multibranch_plan.py` asserts both.
* Slot length is 15 minutes in the daytime chambers and 20 minutes in the evening
  chambers; the evening chamber at Main takes two patients per slot, so the
  capacity-N path is visible as well.

---

## 8. Patient population

60 synthetic patients in `demo-org-001`, all with either a date of birth or a
reported age (never neither), none with a national ID, none with a login.

| Coverage | Count |
|---|---|
| Total | 60 |
| Female / male | 30 / 30 |
| Age 0–12 | 8 |
| Age 13–17 | 1 |
| Age 18–39 | 22 |
| Age 40–59 | 18 |
| Age 60–79 | 10 |
| Age 80+ | 1 |

* **Names** are fictional Bangladeshi combinations across Bengali Muslim, Hindu,
  Buddhist (Barua) and Christian (Gomes, Rozario, Saha) households.
* **Mobiles** are all inside one sequential synthetic block, `01811220001` …
  `01811220060`, in the canonical national form `01XXXXXXXXX`. The block is chosen so
  a reviewer can recognise the whole set as demo data at a glance. **No number is
  claimed to be unallocated** and nothing in this repository sends an SMS or places a
  call to any of them.
* **Addresses** span Dhaka (Gulshan, Dhanmondi, Mirpur, Uttara, Mohammadpur,
  Bashundhara, Badda, Savar, Old Dhaka), Chattogram, Sylhet, Khulna, Rajshahi,
  Barishal, Rangpur, Mymensingh, Cumilla, Gazipur, Bogura, Narsingdi, Feni, Bhola,
  Satkhira, Rangamati and more.
* Children are seeded with child-appropriate names and ages (2, 4, 6, 7, 9, 11, 13)
  because the booking and age rules only look real if a child appears in them.

---

## 9. Appointments and queue — what every doctor and branch has

### 9.1 The appointment window

* **97 calendar days**: 89 past days, today, and a 7-day booking horizon. That
  satisfies the programme's "at least 90 days" requirement and gives the dashboards
  and reports real history while keeping a live board and a bookable week.
* The window rolls with the **facility's operational day** (`Asia/Dhaka`), so a
  re-seed never leaves a stale board.
* Every appointment is generated **from a session the doctor actually publishes** —
  nothing is booked on a day the doctor does not work, in a room the session does not
  use, or at a branch the doctor is not assigned to.
* A patient is never in two chambers at the same moment.

Reference run (seed executed 2026-12-02, operational day 2026-12-02):

| Measure | Value |
|---|---|
| Appointments | **1 770** across **97** days (2026-09-04 … 2026-12-09) |
| `COMPLETED` | 1 264 |
| `NO_SHOW` | 187 |
| `CANCELLED` | 160 |
| `CONFIRMED` | 61 |
| `BOOKED` | 40 |
| `AWAITING_CONFIRMATION` | 35 |
| `CHECKED_IN` / `IN_QUEUE` / `IN_CONSULTATION` | 6 / 6 / 6 |
| `RESCHEDULED` | 5 |
| Main Branch | 1 041 appointments, 8 doctors |
| Dhanmondi Branch | 251 appointments, 3 doctors |
| Uttara Branch | 248 appointments, 2 doctors |
| Chattogram Branch | 230 appointments, 2 doctors |

Per doctor (appointments / past / today / ahead):

| Doctor | Total | Past | Today | Ahead |
|---|---:|---:|---:|---:|
| `demo-dr-001` Dr. Fatima Begum | 115 | 99 | 6 | 10 |
| `demo-dr-002` Dr. Kamal Hossain (flagship) | 339 | 304 | 6 | 29 |
| `demo-dr-003` Dr. Shahnaz Rahman | 92 | 85 | 0 | 7 |
| `demo-dr-004` Dr. Anwar Hossain | 104 | 91 | 6 | 7 |
| `demo-dr-005` Dr. Salma Khatun | 104 | 98 | 0 | 6 |
| `demo-dr-006` Dr. Mizanur Rahman | 140 | 127 | 0 | 13 |
| `demo-dr-007` Dr. Nasrin Akter | 94 | 82 | 6 | 6 |
| `demo-dr-008` Dr. Subrata Kumar Das | 96 | 87 | 0 | 9 |
| `demo-dr-009` Dr. Sabrina Chowdhury | 108 | 98 | 0 | 10 |
| `demo-dr-010` Dr. Tanvir Ahmed | 100 | 94 | 0 | 6 |
| `demo-dr-011` Dr. Farhana Yasmin | 103 | 93 | 0 | 10 |
| `demo-dr-012` Dr. Rezaul Karim | 145 | 128 | 6 | 11 |
| `demo-dr-013` Dr. Ayesha Siddika | 133 | 118 | 6 | 9 |
| `demo-dr-014` Dr. Nurul Absar | 97 | 89 | 0 | 8 |

"Today" is a clinic day for the doctors whose schedule includes that weekday — the
zeroes are doctors who do not hold a chamber on the day of the reference run, which
is the schedule telling the truth, not missing data.

### 9.2 The queue

* **Every doctor on duty today** gets a live board: the first four appointments of
  the day carry the four states a front desk works with, in the order they happen —
  one visit **completed**, one patient **in consultation**, one **waiting** and one
  **checked in / called** — and each of them owns the matching queue entry, so the
  queue and the appointment never disagree.
* **Every doctor** — on duty or not — has queue history from their most recent
  clinic, so a queue report and the doctor's patient list are never empty.
* Today's board also carries a **skipped** call (a missed turn) and a **cancelled**
  entry (an appointment cancelled after check-in), so all six states the programme
  requires are demonstrable: `waiting`, `called`, `skipped`, `in_consultation`,
  `completed`, `cancelled`.
* Two **walk-ins** are seeded on today's board (one of them with a facility priority
  flag and its reason). A walk-in is a first-class flow the product supports, and it
  is the only queue row without an appointment; every other row names the appointment
  it serves, and the report checks that.
* **Tokens** come from the canonical allocator's format: `T-<prefix>-<serial>`, one
  serial per doctor per day (`T-DR002-001`, `T-DR002-002`, …). The organisation's
  `config.token_numbering` carries a per-doctor prefix, so two chambers can never
  print the same token string — and `queue_sequences` is seeded to the highest
  serial issued, so the next real check-in continues the numbering instead of
  re-issuing it.

Reference run: **45** queue rows, **27** of them today (6 doctors on duty × 4 ladder
states + 2 walk-ins + 1 cancelled), states today `called 6, waiting 7, completed 6,
in_consultation 6, skipped 1, cancelled 1`.

---

## 10. Running the demonstration, role by role

Sign in at `http://<host>:3100/` with the username from §4 and the password from §5.
A suggested order that tells one coherent story:

1. **HQ oversight — `org_admin` (or `admin`).**
   Open the organisation and branch overview: five branches, four of them operating,
   the head office with no chambers. Point out that this account reaches every branch
   while a branch administrator reaches only one. Show the organisation-wide dashboard
   and the audit log — the last 90 days of appointments are what the charts read.
2. **Branch administration — `br_admin` (Main), then `dhanmondi_admin`.**
   The branch dashboard is scoped to one branch. Ask the browser for another branch's
   appointment and show the non-disclosing 404 — the boundary is the server's, not the
   menu's.
3. **Reception — `receptionist` (Main).**
   Register a new patient (the mobile block in §8 makes a plausible one easy to
   invent), then book an appointment into a published slot for Dr. Kamal Hossain,
   check a patient in, and show the token on the slip. Print or preview the slip and
   scan the QR to open the public tracking page.
4. **Doctor — `doctor` (Dr. Kamal Hossain, the flagship).**
   The doctor's own board shows today's patients in order: one completed, one in the
   chair, one waiting, one checked in — plus the walk-in. Open a patient record, start
   a consultation, complete it. Show that another doctor's patients are not reachable
   (`dr_fatima`'s list is not in this account's scope).
5. **Assistant — `assistant` (Mr Rakibul Islam, assigned to Dr. Kamal).**
   Check-in for the assigned doctor works; the same action for another doctor is
   refused. That is `staff_doctor_assignments` doing its job, not a hidden button.
6. **Another branch, same product — `uttara_reception` / `dr_rezaul`.**
   Uttara's evening chamber (19:00–23:00) shows a different branch and a different
   shift, with its own board and its own queue.
7. **Public display and tracking.** Open the `main-hall` and `br2-lounge` boards and a
   patient tracking link — no login, nothing beyond that patient's own token.

Every step above uses seeded data: no step requires a first-time set-up during the
demo.

---

## 11. Seed commands and repeatability

Prerequisites: the schema is migrated (`alembic upgrade head`), and the target
database is named by the three test-safety keys (`.env.example`, “Test safety”):

```bash
AMSDP_TEST_MODE=seed
AMSDP_TEST_TARGET=postgresql://<user>@<host>:<port>/<database>   # no password
AMSDP_TEST_CONFIRM=<database>
```

```bash
# Normal run — creates what is missing, refreshes every password hash,
# prunes only the seed's own stale rows from an earlier day:
python3 backend/seed/seed_demo.py

# Also refresh the descriptive fields of rows that already exist
# (names, contacts, locale, demographics, fees) — opt-in, overwrites only
# rows the seed itself owns:
python3 backend/seed/seed_demo.py --refresh-identity

# Read-only report: counts, per-branch and per-doctor coverage, integrity and
# duplicate checks. No test-safety key needed; writes nothing:
python3 backend/seed/seed_demo.py --report

# Destructive reset (development only). Needs AMSDP_ALLOW_DESTRUCTIVE_SEED=1 and
# the three keys; refuses amsdp_demo by name; the audit trail is never deleted:
AMSDP_ALLOW_DESTRUCTIVE_SEED=1 python3 backend/seed/seed_demo.py --reset

# Prove the whole dataset on a throwaway SQLite database, with no server at all:
python3 backend/seed/demo_scratch_selfcheck.py
```

**Repeatability, stated precisely**

* The seed is *ensure-shaped*: a row that exists is left alone (except the password
  hash, the seeded account's branch/doctor scope, and — with `--refresh-identity` —
  its descriptive fields).
* Appointments and queue rows are regenerated deterministically for the current
  operational day; rows the seed created on an earlier day that the current plan no
  longer contains are removed **by the seed's own marker** (`created_by` /
  `added_by = "demo-seed"`). A row a staff member created during a demonstration is
  never touched, and the audit trail is never touched.
* A second run on the same day creates **zero** rows. `demo_scratch_selfcheck.py`
  asserts exactly that, and `tests/test_demo_dataset_scratch.py` asserts it again on
  a fresh database.
* The seed never deletes a branch, doctor or patient that the new dataset no longer
  names; see §12.7.

---

## 12. Known limitations and unsupported roles

### 12.1 No separate “HQ administrator” role

`common.permissions.ROLE_HIERARCHY` has six roles and none of them is an
HQ-specific administrator. Head-office oversight is therefore seeded with
`org_admin`, the only organisation-wide administrative role that exists. Inventing a
role would have changed the authority model, which is a product decision, not a seed
detail.

### 12.2 No nurse role

A nurse is seeded as `assistant`, the canonical role that checks patients in and
reads what the receptionist recorded, and the UI has no nursing surface. A distinct
nurse role would need a matrix change.

### 12.3 No Bangla name columns

`organizations`, `branches` and `doctors` each carry a single `name`. Bilingual
content exists where the schema has it — the speciality catalogue, the symptom
catalogue, the queue-display footers, and `locale` per staff member — but a Bangla
facility or doctor name would need a schema change and is not fabricated into one
column. Facility and patient text in this dataset is English/transliterated; the UI's
own Bangla strings are unaffected.

### 12.4 The head office is a branch record, not a schema concept

`kind: headquarters` lives in `branches.config`. The product does not enforce
“exactly one head office”, and no service behaves differently because of it.

### 12.5 Seeded appointments carry no `slot_allocations` row

The demo seeds each appointment and its chamber snapshot but does **not** claim a
capacity seat (`slot_allocations`) for each seeded booking. The booking screen
therefore sees published capacity rather than seeded demand: a presenter can always
book another patient into a demo day, which is what a demonstration needs. The
consequence is that the seeded board is not, by itself, the product's capacity
guarantee. Recorded here rather than hidden.

### 12.6 Integrity that *is* maintained

* Tokens are unique per (doctor, day) and match the allocator's format (§9.2).
* `queue_sequences` is advanced to the highest seeded serial.
* No appointment sits outside a published session or in a branch the doctor does not
  hold.
* No patient is double-booked at the same moment.
* Every queue row except a walk-in names the appointment it serves.

### 12.7 An existing database is extended, not rewritten

A refresh does not delete a branch, a doctor or an appointment that the new dataset no
longer names. On the Ubuntu host the previously seeded dataset is a subset of this
one, so the refresh adds to it; anything the old seed created that is not in this
dataset stays until an owner-approved reset.

### 12.8 Credentials document status

`docs/demo/AMSDP_Demo_Credentials_V1.1.md` is now the credentials document of record and
lists all 29 accounts (username, role, organisation, branch, doctor scope) with **no
password anywhere**; approval **D-3** commissioned it on 2026-12-02 and it is cited from
§4 rather than duplicating the password scheme.

`docs/demo/AMSDP_Demo_Credentials_V1.0.md` is Product-Owner-controlled (`.clinerules`
§11) and was **not modified**: it is retained unmodified as history. It documents the six
historical accounts and the five password values it printed; those values are dead, because
every seed run re-hashes all 29 accounts from `.env`. Read V1.0 as precedent, never as
current credentials.


### 12.9 What is not verified here

* **PostgreSQL execution.** The dataset was written to an isolated SQLite scratch
  database, and CI's `seed` step then ran `seed_demo.seed()` against **PostgreSQL 16**
  on a database built from scratch (run 46920346453, green). That exercises the write
  path; the dataset **report's numbers on PostgreSQL** are still unproven, because the
  SQLite run printed them. Step 5 of the refresh plan prints them on the host.
* **A browser walk-through** of the journeys in §10 — not performed in this work
  package.
* **Deployment to the Ubuntu host** — deliberately not performed.
* **`_tools/verify_demo_login.sh`** — no Bash on the authoring workstation, so the
  script is unrun until the host refresh.

---

## 13. Where this was verified

| Check | Command | Result |
|---|---|---|
| Data contract (no database) | `python -m pytest tests/test_demo_seed_data.py` | 32 passed |
| Specification and coverage (no database) | `python -m pytest tests/test_demo_multibranch_plan.py` | 25 passed |
| Written dataset on SQLite scratch | `python -m pytest tests/test_demo_dataset_scratch.py` | 21 passed |
| Full dataset self-check (seed twice + report) | `python3 backend/seed/demo_scratch_selfcheck.py` | `SELF-CHECK PASSED: second run added nothing; no integrity or duplicate defect.` |
| CI on commit `b40160f` (GitHub Actions run 46920346453) | backend suite on **PostgreSQL 16** (two pytest steps) + frontend build | **success**, 13 min 00 s |

Nothing was deployed, and the Ubuntu host was not contacted. See
`docs/implementation/AMSDP_Multi_Branch_Demo_Dataset_Implementation_Report_V1.0.md`
for the full evidence table and the governance compliance statement.
