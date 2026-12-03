# AMSDP — Doctor Role Scope Review and Correction V1.0

**Date:** 2026-12-03
**Trigger:** Product Owner's live browser review of the doctor role (`dr_anwar`, Dr. Anwar Hossain,
role `doctor`, doctor record `demo-dr-004`, branch Dhanmondi `demo-br-002`, organization
`demo-org-001`) on the deployed Ubuntu demo, plus an earlier live test in which the same account opened
an appointment belonging to Dr Mizanur Rahman and saw the patient-level details.
**Work-package id:** `DR-SCOPE-01`
**Status:** IMPLEMENTED and TESTED. **NOT VERIFIED in the deployed environment** (no Ubuntu deployment,
no service restart and no browser walk-through were performed — see §8). **Nothing is ACCEPTED.**

This report states, for every observation the owner reported: what the root cause was, where it was
enforced (or not), what changed, what is provably tested, and what is still open. It deliberately does
not claim more than the evidence supports (`.clinerules` §7).

---

## 1. The findings, one by one

| # | Owner's observation | What it actually was | Status |
|---|---|---|---|
| 1 | Sees patient records beyond his own patients | **Defect.** `/api/v1/patients` list and detail were organization-scoped only; a doctor read every patient in the tenant | Fixed |
| 2 | Sees doctors from multiple branches | **Defect.** `/api/v1/doctors` required authentication only and returned every doctor in the organization, with mobile numbers | Fixed |
| 3 | No active queue visible | **Not a permission defect.** `demo-dr-004` genuinely has no live queue entry on the facility day 2026-12-03 (his only entries are 2026-12-02, all `completed`); the live rows belong to dr-002/003/008/010/014. Two real defects sat *behind* the empty screen: the page opened with no doctor selected, and its date default was the **browser's UTC day** | Fixed (screen); data left untouched |
| 4 | Patients table has no pagination, sorting or filtering | **Defect.** The API offered only `q`/`page`/`limit` with a fixed order; the page fetched 50 rows and filtered nothing | Fixed (server-side) |
| 5 | Can see a branch-creation modal (but cannot create) | **Frontend defect, server correct.** The button's condition was `u.role !== 'super_admin'` — inverted and unaware of the capability; the `Branches` menu entry was reachable through `queue.view`. `POST /api/v1/branches` already required `branch.manage` and refused him | Fixed (UI); server unchanged |
| 6 | Queue page has no audio activation control (label requested: `অডিও চালু করুন`) | **Defect.** The control and the label existed, but rendered only when *every* condition held at once (`supported && enabled && activation !== granted`), so it was invisible on an unsupported or not-yet-primed browser and disappeared once enabled | Fixed |
| 7 | Can reach Management Reports (`পরিচালন রিপোর্ট`) — the five BR §43 reports | **Defect.** Both report routes were gated on `appointment.read`, which a doctor holds; with no doctor scope the report covered the whole branch | Fixed (scope); page kept |
| 8 | Dashboard shows queues and bookings for all doctors | **Defect.** `/api/v1/dashboard/today` had no doctor scope and no branch default, and `per_doctor` listed every doctor in the organization | Fixed |
| — | (found while tracing) any signed-in user could read the organization's audit trail | **Defect.** `/api/v1/dashboard/audit` required authentication only — no `audit.read` | Fixed |

## 2. Root cause — the scope was enforced on writes and nowhere on reads

`AuthContext.can_access_doctor()` and BR §8.5 ("enforce branch and doctor assignment scopes **in addition
to** role permissions") already existed, and every **write** path used them: appointment creation,
check-in, walk-in, queue actions, priority, recovery, slips, announcements. Every **read** path did not.

So a doctor holding `appointment.read` could:

* open `GET /api/v1/appointments/{id}` for **any** appointment in their branch and receive the patient's
  name, mobile, visit reason, symptoms and onset — the owner's earlier live observation;
* list the whole branch's day through `GET /api/v1/appointments`, `/list` and `/matches`;
* read the branch's dashboard, the branch's BR §43 report and the organization's doctor directory;
* read every patient in the organization.

Three consequences of the same missing predicate, in three places, which is why the fix is three small
shared helpers rather than a rewrite:

1. `AuthContext.doctor_scope()` — *which doctors may this caller read?* (`None` = no confinement,
   `[]` = fail closed, `[ids…]` = confine).
2. `appt_filters.apply_doctor_scope()` — the one appointment predicate, applied by the grid, the list,
   the match index and the single-record read.
3. `patient._scope_patients()` — the same question for the patient directory, answered from the only
   doctor↔patient relationship the model already records: an appointment.

The branch default was a second, independent gap: `/dashboard/today` and `/dashboard/*` answered the
whole organization when `branch_id` was omitted, so a branch-scoped receptionist could read every
branch's figures by sending no parameter. Reports had already been fixed this way (`scoped_branch`);
the dashboard now is too.

## 3. Endpoints and frontend routes affected

| Layer | Route / file | Change |
|---|---|---|
| Backend | `common/auth.py` | `AuthContext.doctor_scope()`, `AuthContext.may_read_doctor()` |
| Backend | `appointment/appt_filters.py` | `apply_doctor_scope()`, `record_visible()`; applied by `match_index` |
| Backend | `GET /api/v1/appointments` (grid) | doctor scope applied |
| Backend | `GET /api/v1/appointments/list` | doctor scope applied (a foreign `doctor_id` is a 404) |
| Backend | `GET /api/v1/appointments/matches` | doctor scope applied |
| Backend | `GET /api/v1/appointments/{id}` | doctor scope applied (**the leak**) |
| Backend | `GET /api/v1/appointments/{id}/attendance` | doctor scope applied |
| Backend | appointment writes (`_scoped_write_appointment`) | doctor scope folded in as well |
| Backend | `GET /api/v1/dashboard/today`, `/period` | doctor scope + token branch default + `doctor_scope` in the payload |
| Backend | `GET /api/v1/dashboard/audit` | now requires `audit.read`; branch from the token |
| Backend | `GET /api/v1/reports/operational`, `/operational.csv` | doctor scope applied to appointments, queue activity and utilisation |
| Backend | `GET /api/v1/doctors` | confined to the caller's assigned doctor(s) for `doctor`/`assistant` |
| Backend | `GET /api/v1/patients`, `GET /api/v1/patients/{id}` | doctor scope; `sort`/`order`/`name`/`mobile`; `pages` in the payload; `patient.read` required |
| Backend | `GET /api/v1/queue` | payload now carries `facility_today` |
| Frontend | `pages/queue.js` | opens on the caller's own doctor; facility day; scoped picker; explanatory empty state |
| Frontend | `components/queue/QueueAnnouncements.js` | always-present activation control with an honest state |
| Frontend | `pages/patients.js` | server-side paging, sorting, column filters, row-size selector |
| Frontend | `pages/branches.js` | create control gated on `branch.manage` (was `role !== 'super_admin'`) |
| Frontend | `components/AppShell.js` | `Branches` menu no longer reachable through `queue.view` |
| Frontend | `pages/dashboard.js` | recent activity only for `audit.read` holders |
| Frontend | `lib/queue/queue-defaults.js`, `lib/patients/table.js`, `lib/announcements/activation-control.js`, `lib/i18n.js` | the decisions, extracted so they can be tested |

## 4. Permission changes

**No capability was added, removed or granted to any role.** `common/permissions.py` is untouched, and
`frontend/lib/auth.js` mirrors it unchanged (its parity test still passes). What changed is that three
existing rules are now enforced where they were only described:

* BR §8.5 doctor-assignment scope: enforced on reads as well as writes (it was write-only);
* BR §40 / the §8 matrix `audit.read`: required by the audit read that had none;
* BR §8.4 server-side permission enforcement: the two patient reads now declare `patient.read`
  (every role in the matrix already held it, so no caller loses access).

A doctor therefore keeps `patient.read`, `patient.search`, `appointment.read`, `queue.view`,
`queue.consult`, `appointment.create`, `appointment.check_in`, `queue.recover`, `queue.reposition` — they
now apply **inside** the doctor's own scope, which is what BR §7.4 says they mean.


## 5. Tests added, and their results

### 5.1 Backend — `backend/tests/test_doctor_scope_isolation.py` (38 tests, **38 passed**)

The module builds a **disposable SQLite database** from the product's own metadata
(`seed.demo_scratch_selfcheck._create_schema`), binds every service module's `SessionFactory` to it, seeds
two branches, three doctors, three patients, three appointments, one live queue entry and six staff
personas, and mints real JWTs from real `staff_users` rows — so the requests travel the production
dependency chain (token → role → capability → tenant/branch/doctor scope). `amsdp`, `amsdp_demo` and
`amsdp_test` are never opened, which is why this module is safe to run here (`.clinerules` §13.5).

What it proves, by area:

* **Another doctor's appointment is unreadable** — by id (`404`, byte-identical to an unknown id),
  across a branch, through `/attendance`, through the list, through the list with a foreign `doctor_id`
  (`404`), and through the match index (counts only own rows);
* **An unassigned doctor fails closed** — `403` on lists, `404` on a record, and an empty directory;
* **An assistant follows their assignment** — own doctor `200`, other doctor `404`;
* **Patient records** — own patient readable, another doctor's `404` (identical to an unknown id), the
  list derived from their own appointments, an unassigned doctor `403`; the front desk keeps the
  organization-wide directory and can still register a patient (`201`);
* **Paging, sorting and filtering cannot escape the scope** — seven query shapes, all returning only the
  doctor's own row; the desk's page shape (`total`, `pages`, `limit`, order) is asserted; an unknown
  `sort` is a `422`;
* **The directory** — a doctor sees only their own record; the desk and both administrators keep the full
  directory; an unassigned doctor gets an empty list;
* **The dashboard** — a doctor's `total`, `queue_length` and `per_doctor` cover only their own day, and
  `doctor_scope` says so; asking about another doctor is a `404`; the branch administrator still sees the
  branch; a branch-scoped reader omitting `branch_id` is confined to their branch;
* **Audit** — a doctor gets `403`; an organization administrator still gets the list;
* **Reports** — a doctor's report counts only their own appointments (and utilisation rows), a foreign
  `doctor_id` is a `404`, and the branch administrator's report is unchanged and reconciling;
* **Queue** — another doctor's queue is `404`, own queue `200` with `facility_today`, the desk sees the
  live entry;
* **Nothing was widened** — a doctor still cannot create a branch (`403`), an administrator still can
  (`201`), a receptionist still reads their own branch and is still refused another branch (`404`), and
  the organization administrator still sees every branch.

One test deliberately asserts the **pre-fix** query (`tenant + branch` only) *does* return the other
doctor's appointment from this fixture, so the isolation proofs cannot go quiet by accident.

### 5.2 Frontend — `frontend/tests/doctor-scope-ui.test.mjs` (24 tests, **24 passed**)

Executes the extracted decisions and pins the page contracts: the queue opens on the caller's own doctor,
the facility day beats the browser's UTC date, the picker is confined, the three empty-state facts are
distinguished, the audio control is present in every state (`action`/`on`/`blocked`/`off`/`unsupported`/
`pending`) and never calls a queue endpoint, `অডিও চালু করুন` is the Bangla label, the patients table
builds its query (and cannot page or sort in the browser), branch creation asks for `branch.manage`, the
`Branches` menu no longer reaches a doctor through `queue.view`, and the dashboard asks for activity only
with `audit.read`.

### 5.3 Regression suites executed in this work package

| Suite | Command | Result |
|---|---|---|
| Frontend unit + contract | `node --test tests/*.test.mjs` (frontend) | **736 tests, 734 pass, 0 fail, 2 pre-existing skips** |
| Frontend production build | `npm run build` | **exit 0** — every page compiles, including the rewritten ones |
| Backend new module | `pytest tests/test_doctor_scope_isolation.py` | **38 passed** |
| Backend collection (import health) | `pytest tests --collect-only` | **1,232 tests collected, 0 errors** |
| Backend DB-free regression | `pytest tests/test_collection_purity.py tests/test_denial_audit_contract.py tests/test_report_export.py` | **64 passed** |

**Not executed, and why:** every PostgreSQL-backed module (`test_appointment_list.py`,
`test_check_in_permissions.py`, `test_operational_reports.py`, `test_queue.py`, …). They purge business
rows, the safety harness refuses to start them without `AMSDP_TEST_MODE=destructive` against a
confirmed target (and it did refuse, correctly, when a mixed selection was attempted), and no dedicated
test database exists yet (`.clinerules` §13.5). They are **unexecuted**, not passing. One existing
frontend contract test was updated deliberately: `banglanamesense-integration.test.mjs` pinned the old
`fetch('/api/v1/patients?q=')` string and the role list on the Register button; the registration path
itself was kept byte-compatible, and the two assertions now describe the capability gate and the
`patientQuery` builder instead.


## 6. Findings that were legitimate behaviour, not defects

Recorded so they are not "fixed" twice:

1. **Reports are not a defect for a doctor to reach — the scope was.** BR §43 permits the report types and
   the §8 matrix gives every front-desk role `appointment.read`; a doctor's own operational figures are
   within BR §7.4. The page is therefore kept and the figures are confined. Whether a doctor should have
   reports *at all* is a product question (§7, P-DRS-2), not a bug.
2. **The patient directory is organization-wide for the staff roles — deliberately.** BR §6.1/§6.2 and
   §10.8 share patient records across the branches of one organization precisely so that registration and
   duplicate-warning work. Receptionist, assistant, branch admin and organization admin keep it; only the
   doctor's view is narrowed.
3. **The backend already refused branch creation to a doctor.** `POST /api/v1/branches` requires
   `branch.manage`. The defect was the interface offering a form that could not work, and the menu entry
   that led there.
4. **The empty queue was largely the demo data.** `demo-dr-004` has no queue entry on 2026-12-03 — only
   three `completed` entries on 2026-12-02. The live demonstration queue runs on dr-002/003/008/010/014.
   No row was created, moved or edited to make the screen look busier (owner instruction; BR §24–§27).
5. **The audio control did exist, with the requested Bangla label.** It was unreachable in practice, which
   is a real defect of presentation, not of vocabulary: `enableAudio` already reads `অডিও চালু করুন`.
6. **Queue writes were already correctly scoped** (`get_queue`, `queue_action`, priority, recovery, slip,
   announcements all call `can_access_doctor`), which is why the review found no queue-write escalation.

## 7. Unresolved product-owner decisions

> **Answered 2026-12-02 — P-DRS-1, P-DRS-2 and P-DRS-3 are all APPROVED.** The Product Owner's answers
> are recorded in `docs/decisions/AMSDP_Owner_Decisions_2_December_2026_V1.0.md` and applied in **§10**
> below. The text of this section is preserved exactly as written when the questions were open, because
> it is the record of what was asked and why; it is no longer a list of open items.

None of these blocks the work above — the implementation takes the reading that needs no new decision
(BR §7.4 + §8.5, fail closed). Each is a question the owner may answer differently.

### P-DRS-1 — May a doctor see the organization's patient directory (not only their own patients)?

**Evidence.** The patient model has no `doctor_id`; the only relationship recorded is an appointment. BR
§6.2 shares the directory across the organization, and the matrix deliberately does **not** give a doctor
`patient.create`, while AMSDP-APPT-OWNER-DECISIONS-01 (Q1) describes a doctor "registering and checking in
their own walk-in patients" when no receptionist is present.
**Implemented now.** A doctor's patient reads are confined to patients who have an appointment with them.
A doctor who needs a *brand-new* patient cannot register one — and could not before this change either,
because they hold no `patient.create`; the confinement therefore removes no capability, but it does mean
a doctor working alone cannot take a first-time patient.
**Options.** (a) Keep as implemented — first-time registration is the front desk's job. (b) Grant the
doctor role `patient.create` and let a doctor add a patient while booking (a matrix change, needs this
decision). (c) Add a narrow "lookup for booking" capability that searches without revealing history.
**Recommendation.** (a), with (b) as the answer if the owner wants the doctor-alone scenario to include
new patients. **Needs the owner; nothing was granted.**

### P-DRS-2 — Should a doctor have access to Management Reports at all?

**Evidence.** BR §43 lists the permitted report content; it does not say which roles may read reports. The
matrix grants `appointment.read` to doctor and assistant, and the reports route is gated on exactly that.
**Implemented now.** The page stays; both routes are confined to the caller's own doctor scope, so a doctor
sees their own day and nobody else's.
**Options.** (a) Keep own-scoped (implemented). (b) Remove reports from the doctor's menu and gate the
routes on a new capability (a matrix change). (c) Allow branch-wide read-only figures for a doctor.
**Recommendation.** (a) — it is the BR §7.4 answer and it needed no invented capability.

### P-DRS-3 — Should a doctor see a read-only branch directory of doctors?

**Evidence.** A doctor has `appointment.create`, and booking needs to know *which* doctor the appointment is
for. In the current flows a doctor books for themselves; the front desk books for anyone.
**Implemented now.** A doctor's directory is their own record; an assistant's is their assigned doctor(s).
**Options.** (a) Keep as implemented. (b) A read-only branch directory without mobile numbers.
**Recommendation.** (a) until a doctor-to-doctor booking workflow is approved.

### Carried over, still open (unchanged by this work)

* **DV-6** — the tenant holds two branches named "Uttara Branch" (`demo-br-003`/`BR-UPH-003` seeded, and
  `907face5-…`/`BR_UPH-003` created through the API). Rename, deactivate or keep is the owner's call;
  nothing was changed.
* **P10** — the owner's browser click-through of the deployed demo has never been performed.
* **D-8** — a verified backup has never been restored.


## 8. Remaining deployment and browser-verification steps

Nothing in this work package was deployed. The Ubuntu host still runs the images built from `f50e48d`
(plus the documentation-only commits after it). **At the time of writing the host was not answering SSH**
(`ssh -o BatchMode=yes shomonrobie@192.168.68.108` timed out; it answered earlier in the same session for
the read-only queue probe), so even the bundle transport that would update the host's *repository* could
not be performed. That changes nothing about the code, which is published on `hackathon-mvp`, but it does
mean the host's working tree and images are both behind this work package. To verify, in order:

1. Review the diff and commit (this work package) on `hackathon-mvp`.
2. Transport to the host by the established bundle path (`git bundle verify` on both machines, then
   `git merge --ff-only`), since the host cannot fetch.
3. **Owner approval required** to rebuild images and recreate the service containers: that touches running
   demo services and is outside the commit/push authority in `.clinerules` §14.3.
4. Then, signed in as `dr_anwar` in a browser:
   * **Dashboard** — the per-doctor panel lists **only** Dr Anwar; the recent-activity panel is **gone**
     (no `audit.read`); the figures are his own day;
   * **Appointments** — the grid and list show only his appointments; another doctor's appointment by id
     is *not found*;
   * **Patients** — the table pages, sorts by name/mobile, filters by name/mobile, and lists only
     patients he has appointments with;
   * **Queue** — opens on his own board for the facility's day, with an explicit `অডিও চালু করুন` control
     and an empty state that says the queue is empty instead of showing a blank table. **Expect an empty
     board:** the demo data has no live queue for `demo-dr-004` on 2026-12-03; this is data, not a defect
     (§6.4);
   * **Reports** — reachable, with his own figures only;
   * **Branches** — no `Branches` menu entry and no creation control anywhere;
   * **Doctors** — his own record only.
5. Cross-check the other roles: receptionist (patients, appointments, check-in, queue), assistant
   (assigned doctor), branch admin (facilities, staff, branch dashboard, branch report, audit), org admin
   (all branches), super admin (platform).

## 9. Governance and skill compliance (`.clinerules` §6)

| Item | Detail |
|---|---|
| Documents read | `docs/governance/AMSDP_Docs_Index_V1.0.md`; `docs/product/AMSDP_Business_Rules_V1.0.md` (§6, §7, §8, §9, §10, §40, §43); `docs/demo/AMSDP_Demo_Credentials_V1.1.md` (the `doctor` role's stated scope); the governance assessment |
| Skills | **None installed** (`.clinerules` §5). No skill was used, and none is claimed. The work used the governance documents above and the existing code patterns |
| Non-negotiables honoured | Tenant key is `organization_id`; org/branch derived from the token, never the body; out-of-scope answers are non-disclosing `404`; denials are recorded by the existing denial-audit middleware; no secret read, written or quoted; no schema change, no migration; no `.env` or credential change; no demo data created, edited or deleted; no service restarted or deployed; no git history rewritten |
| Evidence levels | IMPLEMENTED: the code exists and is reachable. TESTED: the suites in §5 ran in this tree, with the results stated. **VERIFIED: no** — no second independent artefact (browser run, live API call against the deployed stack) exists yet for the fixed behaviour, so §8 is outstanding |
| Deliberate deviations | (1) One existing frontend contract test was updated (§5.3, with its reason recorded). (2) A doctor's patient scope uses the appointment-linked reading of BR §7.4 and raises P-DRS-1 rather than inventing a new patient relationship model. (3) The empty queue was **not** seeded to look healthier |
| Open items | P-DRS-1, P-DRS-2, P-DRS-3, DV-6, P10, D-8 |
| Acceptance | **Nothing is ACCEPTED.** Acceptance is the Product Owner's act alone |

---

## 10. The three decisions, answered and applied (2026-12-02)

The Product Owner answered §7 in full on 2 December 2026. The record is
`docs/decisions/AMSDP_Owner_Decisions_2_December_2026_V1.0.md`; this section states what changed in
the tree as a result, and what did not.

### 10.1 P-DRS-1 — doctor patient access: **APPROVED**, unchanged

The appointment-linked scope implemented in §2 stands as the approved rule. **No code changed.** The
decision also requires the confinement on patient lists, search, detail, history, appointment details
and exports; the product has **no** patient-history route and **no** patient export — history is read
through the scoped appointment routes, and the only export in the product is the BR §43 operational
report — so the requirement is met by the routes that exist. `patient.create` was **not** granted and the
matrix is untouched.

### 10.2 P-DRS-2 — Management Reports: **APPROVED**, own figures only

The page stays and the scope implemented in §3 stands. **No code changed.** BR §43 is one report with
five dimensions (`reports._build_report`), and `GET /operational.csv` calls the same builder, so the
export cannot carry figures the screen would not. The new test module re-proves, in both directory
modes, that a doctor's `by_doctor` list contains only their own record and that naming a colleague is a
`404`.

### 10.3 P-DRS-3 — doctor directory: **APPROVED, admin-configurable** — implemented

This is the only part of the decision that needed new code.

| Layer | File | What it does |
|---|---|---|
| Policy (no DB) | `backend/common/doctor_directory.py` | The two modes, the default, normalisation of a corrupt block, merge/validate, and the presentation rule for a directory entry |
| HTTP | `backend/organization/doctor_directory_config.py` | `GET` for any member, `PUT` for `org.manage`; audit with before/after; no-op saves write nothing; foreign org `404`; unknown mode `422` |
| Scope | `backend/doctor/directory.py` | The same three-state contract as §2 (`None` / `[]` / `[ids]`), with the branch drawn from the token |
| Enforcement | `backend/doctor/main.py`, `backend/doctor/profile.py` (`scoped_doctor`) | List, search, detail, photograph, specialities and branch reads all answer an out-of-scope doctor exactly like a missing one |
| Client rules | `frontend/lib/doctors/directory-visibility.js` | Reading the answer, the changed-field-only save, who may change it, what a clinical role is told, how a withheld number renders |
| Screen | `frontend/pages/doctor-directory-settings.js`, `frontend/components/AppShell.js`, `frontend/pages/doctors.js` | The setting (nav: `org.manage`), the mode notice, and `ddMobileHidden` instead of an empty cell |

**Where the setting lives:** `organizations.config["doctor_directory"]` — the existing settings
mechanism (`notification_config`, `queue_config`, `appointment_config` do the same). **No new table, no
new settings subsystem, no migration**, so the decision's "prepare a migration but do not apply it"
branch was never reached.

**The default holds for every existing organization**, because the reader treats a missing key, an
unknown value and a corrupt block identically — and the tests assert that for six malformed shapes plus a
live organization row with no key.

**Nothing else moved.** The assistant's assigned-doctor scope is identical in both modes; the front desk,
branch administrators and organization administrators keep the whole tenant directory with mobile
numbers visible; `common/permissions.py` is untouched and the permission mirror still passes its parity
test; no capability was added or removed.

**Sensitive fields.** A doctor reading a colleague sees `mobile: ""` and `mobile_visible: false`. No
approved business rule grants a doctor another doctor's personal number, which is the condition the
decision set, so none is exposed.

### 10.4 Evidence for §10

| Run | Result |
|---|---|
| `pytest tests/test_doctor_directory_scope.py` (new, 28 tests) | **28 passed** |
| `pytest tests/test_doctor_scope_isolation.py` (from §5.1, unchanged) | **38 passed** |
| Both in one run | **66 passed** |
| `node --test tests/doctor-directory-visibility.test.mjs` (new, 16 tests) | **16 passed** |
| `node --test tests/*.test.mjs` | **752 tests, 750 pass, 0 fail, 2 pre-existing skips** |
| `npm run build` | **exit 0** |
| `pytest tests --collect-only` | **1,258 collected, 0 errors** |
| `pytest tests/test_collection_purity.py tests/test_denial_audit_contract.py tests/test_report_export.py` | **64 passed** |

Both new backend modules use a disposable SQLite database and bind each service's `SessionFactory` to
it; `amsdp`, `amsdp_demo` and `amsdp_test` are never opened. The PostgreSQL-backed modules remain
**unexecuted**.

**Levels.** P-DRS-3 is **IMPLEMENTED** and **TESTED**. **VERIFIED is not claimed** — no browser run and
no live API call against the deployed stack. **Nothing is ACCEPTED.**

### 10.5 What this does not resolve

§8's deployment steps are unchanged and still gated on the owner's approval: the host must be updated,
images rebuilt, and the walk-through performed. **DV-6**, **P10** and **D-8** are untouched.

§9's *Open items* and *Acceptance* rows, and §7's option lists, record the state at the time of writing.
§10.1–§10.3 supersede the three product questions; nothing else in §9 changed — in particular the
acceptance position, which is still **nothing ACCEPTED**.

---

**Where this report lives:** `docs/security/AMSDP_Doctor_Role_Scope_Review_and_Correction_V1.0.md`
(`.clinerules` §11 — an auth/RBAC/tenancy change belongs in `docs/security/`). Registered in
`docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` §69 (the correction) and **§70** (the decisions
and P-DRS-3), and `docs/governance/AMSDP_Docs_Index_V1.0.md` Revisions 111 and **112**. The decisions
themselves are recorded in `docs/decisions/AMSDP_Owner_Decisions_2_December_2026_V1.0.md`.

