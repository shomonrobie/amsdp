# AMSDP Demo Credential Sheet — V1.1

| | |
|---|---|
| **Version** | 1.1 |
| **Date** | 2026-12-02 |
| **Status** | **Authoritative** for the 29-account multi-branch demo dataset. Supersedes V1.0 (retained unmodified as history) |
| **Companion** | `docs/demo/AMSDP_Bangladesh_Multi_Branch_Demo_Guide_V1.0.md` (what the dataset contains, role by role) |
| **Written by** | Approval **D-3** — the Product Owner instructed this reconciliation |
| **Contains** | Usernames, roles, organisations and branches. **No password, no hash, no token** |

> **No credential appears in this document.** The demonstration password lives only in
> the gitignored `.env` on the host that runs the demo (`.clinerules` §3, §12). Read it
> there; never copy it into a report, a log, a commit or a chat message.

---

## 1. What changed from V1.0, and why V1.0 must not be used

V1.0 described the **six-account, single-branch** dataset and printed five account
passwords in plain text. Both are obsolete:

| V1.0 said | The dataset now does |
|---|---|
| 6 accounts | **29 accounts** — three at the head office, one branch administrator / receptionist / assistant per operating branch, and one login per doctor |
| one branch (`BR-UPH-001`) | **five branch records** — a head office (`demo-br-hq`) plus four operating branches (`demo-br-001` … `demo-br-004`) |
| five passwords printed in Git | **one shared demonstration password** read from `.env`; optional per-account overrides; **nothing printed anywhere** |
| "in-memory stores reset when containers restart" | a **PostgreSQL** database (`amsdp`); the seed is re-runnable and idempotent |
| re-seed via `pytest backend/tests/test_e2e.py` | re-seed via `backend/seed/seed_demo.py` (guide §11) |

The five values printed in V1.0 predate the single-password scheme. **Treat them as
dead**: the seed re-hashes every one of the 29 accounts from `.env` on each run, so
after a refresh only `.env` decides what works. V1.0 is kept because history is never
deleted (`.clinerules` §11), not because it is safe to copy from.

---

## 2. The password: where it comes from

| Question | Answer |
|---|---|
| Which key? | `AMSDP_DEMO_PASSWORD` in the gitignored `.env` at the repository root |
| Per-account override? | `AMSDP_DEMO_PASSWORD_<USERNAME>` (upper case, e.g. `AMSDP_DEMO_PASSWORD_DR_FATIMA`) **takes precedence** over the shared value. The dataset needs none |
| How is it applied? | `seed_demo.py` bcrypt-hashes it per account. A re-run re-hashes **all 29**, so a rotation is all-or-nothing |
| If it is missing? | The seed refuses: unset for a **new** account aborts the run; a placeholder (`replace-me`, `changeme`, …) or a value shorter than 8 characters aborts it too |
| How do I prove sign-in before a demo? | `_tools/verify_demo_login.sh` — signs in every account through the same endpoint the browser uses, prints `OK`/`FAIL` with role and HTTP status, never the password or token |
| Which base URL? | `http://192.168.68.108:3100` (`AMSDP_PUBLIC_BASE_URL` in the host `.env`); on the host itself `http://localhost:3100` also works |

**Host configuration state at the time of writing (verified 2026-12-02, read-only, reported as
PASS/FAIL only).** The shared key `AMSDP_DEMO_PASSWORD` was **absent** from the host `.env`
(**FAIL**), and six legacy per-account keys were present whose values were **not** the specified
shared password. That was approval item **D-4** in
`docs/deployment/AMSDP_Multi_Branch_Demo_Deployment_Proposal_V1.0.md` §9. No password was read
out, printed or changed.

**Post-deployment state (2026-12-03, after D-4 was executed — supersedes the paragraph above).**
The shared key is now present in the host `.env` **exactly once**, the six legacy per-account
overrides are gone (12 lines → 7, mode `600`, unrelated keys preserved by set comparison), and
nothing was ever echoed: the setter read the value from standard input and the read-back reported
booleans and lengths only. The seed then validated and re-hashed **all 29** accounts inside a
single transaction, and `_tools/verify_demo_login.sh` signed in **29/29** through the frontend
proxy (`OK HTTP 200`, each with the role the table below predicts). Execution record:
`docs/deployment/AMSDP_Multi_Branch_Demo_Deployment_Execution_Record_V1.0.md`.

This table is the **authoritative list of accounts**; `.env` on the host is the **only**
authoritative source of the value. To read it yourself, on the host:

```bash
grep '^AMSDP_DEMO_PASSWORD=' /home/shomonrobie/amsdp/.env
```

That prints to your terminal and nowhere else. Do not paste the output into a document, a commit,
a log or a chat message — `.clinerules` §3 and §12 apply to the owner too, because a shared demo
password in Git is a password in every clone for ever.

---

## 3. The 29 accounts — head office (`demo-br-hq`, organisation-wide)

Organisation for every account below: **`demo-org-001` — Uposhak Hospital (code `UPH-001`)**.

| # | Username | Role | Branch | Doctor scope | Persona |
|---|---|---|---|---|---|
| 1 | `admin` | `super_admin` | `demo-br-hq` | — | Md. Shafiqur Rahman — platform administrator |
| 2 | `org_admin` | `org_admin` | `demo-br-hq` | — | Nusrat Jahan Chowdhury — organisation administrator |
| 3 | `hq_admin` | `org_admin` | `demo-br-hq` | — | Farhana Rashid — head of hospital operations |

## 4. Main Branch — `demo-br-001` (Gulshan)

| # | Username | Role | Branch | Doctor scope | Persona |
|---|---|---|---|---|---|
| 4 | `br_admin` | `branch_admin` | `demo-br-001` | — | Md. Tanvir Hasan |
| 5 | `receptionist` | `receptionist` | `demo-br-001` | — | Sabina Akter |
| 6 | `assistant` | `assistant` | `demo-br-001` | `demo-dr-002` | Rakibul Islam |
| 7 | `doctor` | `doctor` | `demo-br-001` | `demo-dr-002` | Dr. Kamal Hossain — **flagship doctor persona** |
| 8 | `dr_fatima` | `doctor` | `demo-br-001` | `demo-dr-001` | Dr. Fatima Begum |
| 9 | `dr_shahnaz` | `doctor` | `demo-br-001` | `demo-dr-003` | Dr. Shahnaz Rahman |
| 10 | `dr_mizanur` | `doctor` | `demo-br-001` | `demo-dr-006` | Dr. Mizanur Rahman — works two branches |
| 11 | `dr_nasrin` | `doctor` | `demo-br-001` | `demo-dr-007` | Dr. Nasrin Akter |
| 12 | `dr_subrata` | `doctor` | `demo-br-001` | `demo-dr-008` | Dr. Subrata Kumar Das |
| 13 | `dr_sabrina` | `doctor` | `demo-br-001` | `demo-dr-009` | Dr. Sabrina Chowdhury |
| 14 | `dr_tanvir` | `doctor` | `demo-br-001` | `demo-dr-010` | Dr. Tanvir Ahmed — BMDC *pending verification* |

## 5. Dhanmondi Branch — `demo-br-002`

| # | Username | Role | Branch | Doctor scope | Persona |
|---|---|---|---|---|---|
| 15 | `dhanmondi_admin` | `branch_admin` | `demo-br-002` | — | Shahidul Alam |
| 16 | `dhanmondi_reception` | `receptionist` | `demo-br-002` | — | Ayesha Siddika |
| 17 | `dhanmondi_assistant` | `assistant` | `demo-br-002` | `demo-dr-004` | Md. Jashim Uddin |
| 18 | `dr_anwar` | `doctor` | `demo-br-002` | `demo-dr-004` | Dr. Anwar Hossain — Orthopedics |
| 19 | `dr_salma` | `doctor` | `demo-br-002` | `demo-dr-005` | Dr. Salma Khatun — Gynecology |

## 6. Uttara Branch — `demo-br-003`

| # | Username | Role | Branch | Doctor scope | Persona |
|---|---|---|---|---|---|
| 20 | `uttara_admin` | `branch_admin` | `demo-br-003` | — | Kazi Nazrul Islam |
| 21 | `uttara_reception` | `receptionist` | `demo-br-003` | — | Sumaiya Islam |
| 22 | `uttara_assistant` | `assistant` | `demo-br-003` | `demo-dr-011` | Tanjina Akter |
| 23 | `dr_farhana` | `doctor` | `demo-br-003` | `demo-dr-011` | Dr. Farhana Yasmin — General Medicine |
| 24 | `dr_rezaul` | `doctor` | `demo-br-003` | `demo-dr-012` | Dr. Rezaul Karim — Cardiology |

## 7. Chattogram Branch — `demo-br-004`

| # | Username | Role | Branch | Doctor scope | Persona |
|---|---|---|---|---|---|
| 25 | `chattogram_admin` | `branch_admin` | `demo-br-004` | — | A.K.M. Rafiqul Islam |
| 26 | `chattogram_reception` | `receptionist` | `demo-br-004` | — | Moushumi Chowdhury |
| 27 | `chattogram_assistant` | `assistant` | `demo-br-004` | `demo-dr-013` | Md. Imran Hossain |
| 28 | `dr_ayesha` | `doctor` | `demo-br-004` | `demo-dr-013` | Dr. Ayesha Siddika — Pediatrics |
| 29 | `dr_absar` | `doctor` | `demo-br-004` | `demo-dr-014` | Dr. Nurul Absar — General Medicine |

Every username above is exactly the string `seed_demo.py` writes and
`_tools/verify_demo_login.sh` signs in. A name that looks plausible but is not in this
table (for example `br_admin_dhanmondi`) **does not exist**.


---

## 8. Counts, and the cross-checks that must agree

| Measure | Expected | Why it matters |
|---|---|---|
| Accounts | **29** | `verify_demo_login.sh` signs in exactly the list `seed_demo.py` writes |
| `super_admin` | 1 | `admin` |
| `org_admin` | 2 | `org_admin`, `hq_admin` |
| `branch_admin` | 4 | one per operating branch; **none at the head office** |
| `receptionist` | 4 | one per operating branch |
| `assistant` | 4 | one per operating branch, doctor-scoped |
| `doctor` | 14 | one login per doctor, each scoped to its own doctor row |
| Accounts at `demo-br-hq` | 3 | `admin`, `org_admin`, `hq_admin` |
| Accounts per operating branch | 11 / 5 / 5 / 5 | Main Branch also carries the eight branch doctors' logins; `dr_mizanur` is cross-listed to Dhanmondi but his login sits at `demo-br-001` |

The old single-branch sheet described a **nurse** and an **HQ-only role**; neither exists.
Both are recorded as limitations in the guide rather than invented here.

## 9. What each role can reach (server-enforced)

| Role | Scope | Typical screens |
|---|---|---|
| `super_admin` | every organisation | organisations, branches, platform admin |
| `org_admin` | its own `organization_id` only | branches, doctors, staff, schedules, reports |
| `branch_admin` | one `branch_id` inside one organisation | its branch's doctors, schedules, queue, reports |
| `receptionist` | one branch | registration, booking, check-in, queue |
| `assistant` | one branch, its assigned doctor(s) | board, call next, slip reprint |
| `doctor` | its own doctor row only | its own queue, consultations |

Cross-tenant and cross-branch requests fail closed with **404**, never 403, and the denial
is audited. Hiding a button is not authorisation: every rule above is enforced by
`backend/common/permissions.py` and the per-service scope checks, not by the UI.

## 10. Before every demonstration

```bash
# on the Ubuntu host, from the repository root, with .env present
_tools/verify_demo_login.sh            # signs in all 29; prints OK/FAIL, never a secret
backend/seed/seed_demo.py --report     # counts, per-branch and per-doctor coverage
```

Neither command writes to the database. `--report` needs no test-safety keys; the seed
itself does (guide §11).

## 11. Change log

| Version | Date | Change |
|---|---|---|
| 1.0 | 2026-11-26 | Six accounts, one branch, five passwords printed. Superseded |
| **1.1** | **2026-12-02** | **Reconciled with the 29-account dataset: roles, organisations and branches listed; passwords removed from the document entirely; password scheme, verification and host PASS/FAIL recorded; RBAC table corrected to `backend/common/permissions.py`** |
| 1.1 (revision 2) | 2026-12-03 | Host-state paragraph updated after **D-4** was executed and the deployment completed: shared key present once, legacy overrides retired, 29/29 sign-ins proven; the 29 accounts re-verified row by row against the live database (usernames, roles, branch ids, doctor scopes — identical); still no password, hash or token in this file |

**Open items at revision 2.**

- **P10** — the owner's own browser walk-through of the demonstration has not been performed. HTTP
  reachability and 29 authenticated logins are proven; that a human can click through is not.
- **DV-6** — the tenant holds **two** branches named "Uttara Branch" (seeded `demo-br-003` /
  `BR-UPH-003`, and a staff-created `BR_UPH-003`). No account in this sheet belongs to the
  duplicate; renaming or deactivating it is an owner decision and neither was done.
- **D-4** is **discharged** (2026-12-03) and is no longer an open item. **D-8** — the verified
  backup was never restored; it exists in case a restore is ever wanted.

