# AMSDP — Demo Account Operator Guide V1.0

> **Task ID:** `AMSDP-W1.1-CLOSEOUT-W1.3-2026-11-28` · **Written:** 28 November 2026
> **Status:** active operator instruction for the **synthetic** demo accounts created by
> `backend/seed/synthetic_scenario.py` (W1.1 close-out / W1.3).
> **Related:** `docs/operations/AMSDP_Synthetic_Scenario_Runbook_V1.0.md` (how to plan, write and validate the
> dataset), `docs/implementation/AMSDP_W1.1_Closeout_and_W1.3_Role_Coverage_Implementation_Report_V1.0.md`
> (what was built and what was proven), `docs/demo/AMSDP_Demo_Credentials_V1.0.md` (the **deployed demo's**
> credentials — owner-controlled, unchanged by this work).

---

## 1. What this guide is for

The synthetic scenario creates **35 staff accounts across 3 organisations**. This guide says how an operator
obtains and uses those credentials **without a secret ever entering the repository, a report, a log, a screenshot
or a chat message**.

It does not contain a single password. That is deliberate and it is the point: `.clinerules` §3 forbids exposing
credentials, so a guide that listed them would be the leak it is supposed to prevent.

---

## 2. Two account families — do not mix them up

| | Deployed demo (`backend/seed/seed_demo.py`) | Synthetic scenario (`backend/seed/synthetic_scenario.py`) |
|---|---|---|
| Accounts | **6**: `admin`, `org_admin`, `br_admin`, `receptionist`, `doctor`, `assistant` | **35**, one per role per scope (see §4) |
| Usernames | bare role names | all prefixed `scn-` |
| Scope | one organisation, two branches | 3 organisations, 6 branches, 14 doctors |
| Password source | `AMSDP_DEMO_PASSWORD_<USERNAME>`, else `AMSDP_DEMO_PASSWORD` | `AMSDP_SCENARIO_PASSWORD_<ROLE>`, else `AMSDP_SCENARIO_PASSWORD` |
| Written by | `_tools/init_demo_env.sh` / the demo seed on the demo host | `--apply --confirm-write` into a **scratch** database |

**The deployed demo's accounts and credentials are unchanged.** W1.3 adds a second, isolated set; it does not
rename, rotate or reuse the six accounts above, and a test asserts the two sets cannot collide
(`tests/test_role_coverage.py::test_no_synthetic_account_shadows_a_deployed_demo_account`).

---

## 3. Obtaining a passphrase (never from this repository)

1. Generate one locally. Any of these is fine:
   - `openssl rand -base64 24`
   - `python -c "import secrets; print(secrets.token_urlsafe(24))"`
2. Put it in the **gitignored** `.env` on the host that will run the seed, as
   `AMSDP_SCENARIO_PASSWORD_<ROLE>` (`ORG_ADMIN`, `BRANCH_ADMIN`, `RECEPTIONIST`, `ASSISTANT`, `DOCTOR`), or a
   single `AMSDP_SCENARIO_PASSWORD` shared by all five roles.
3. Confirm the file is ignored: `git check-ignore -v .env` must print a rule. If it prints nothing, **stop** — do
   not write the file.
4. Never pass a passphrase on the command line (it lands in shell history), never echo it, never paste it into a
   ticket or a report.

The writer reads the variable itself, hashes the value with **bcrypt** and stores only the hash. The plan never
contains a passphrase, a hash or a token — a property the planner validates on every build
(`_scan_for_credentials`) and the tests assert.

---

## 4. The synthetic roster

| Role | Username pattern | Scope carried by the row | Count |
|---|---|---|---|
| `org_admin` | `scn-<org>-orgadmin` | organisation only (no branch) | 3 |
| `branch_admin` | `scn-<branch>-bradmin` | one branch | 6 |
| `receptionist` | `scn-<branch>-recep` | one branch | 6 |
| `assistant` | `scn-<branch>-assist` | one branch **and** one doctor | 6 |
| `doctor` | `scn-doc-<doctor>` | one doctor, plus a `staff_doctor_assignments` row | 14 |

`<org>` is `101` / `201` / `301`; `<branch>` is `111`, `112`, `211`, `212`, `311`, `312`; `<doctor>` is
`111`…`116`, `211`…`214`, `311`…`314`. Every address is `<username>@synthetic.amsdp.invalid` — `.invalid` is
reserved by RFC 2606, so it can never resolve to a real mailbox.

**There is no patient account at all.** A patient reaches their own appointment and queue status through the
tracking-token flow (the QR on the printed slip → `/track/<token>`), never through a shared login. W1.3 requires
that, and a test enforces it (`test_the_dataset_creates_no_patient_login`).

---

## 5. Creating the accounts

```bash
# 1. Plan only — no database, no credential needed.
python -m seed.synthetic_scenario --plan

# 2. Write into a SCRATCH database (see the runbook for the preflight rules).
python -m seed.synthetic_scenario --apply --confirm-write --target "$SCRATCH_DSN"

# 3. Read back: the report lists the accounts by role and never prints a passphrase.
python -m seed.synthetic_scenario --validate --target "$SCRATCH_DSN"
```

* If **no** passphrase variable is set, `--apply` **refuses before writing anything** and names the variable to
  set. The refusal is the feature.
* `--skip-staff` writes the dataset without the 35 accounts (and without the boards' creator link). Use it when
  you want the appointments and queue only.
* The write is idempotent: re-running creates no account, changes no hash and re-hashes nothing that already
  exists. To rotate, change the variable and re-run against a **fresh** scratch database — the writer never
  rewrites an existing account.

---

## 6. Using an account

1. Sign in at the staff login (`POST /api/v1/staff/login`, or the UI at `/`) with the `scn-…` username and the
   passphrase from `.env`.
2. The token carries the account's **organisation**, **branch** and **doctor assignments** — they are never read
   from the request body, so switching branch in a UI cannot widen an account.
3. What each role can and cannot do is the permission matrix (`backend/common/permissions.py`), pinned by
   `backend/tests/test_role_coverage.py`:

| Role | Demonstrates (allowed) | Must be refused |
|---|---|---|
| `org_admin` | staff, facility, doctor, schedule and appointment management, audit read, any branch of **its own** org | any other organisation (`404`), `platform.*` |
| `branch_admin` | its branch's patients, appointments, queue, facility, audit read | `staff.manage`, `org.manage`, another branch (`404`) |
| `receptionist` | register patient, book, reschedule, cancel, check in, manage queue, read facility and symptom catalogue | `patient.update`, `audit.read`, `schedule.read`, `queue.consult`, another branch (`404`) |
| `doctor` | read patients, read own schedule and appointments, check in own patients, consult, recover/reposition in the queue | `appointment.modify`, `queue.manage`, `patient.create`, **another doctor's** records |
| `assistant` | read patients, read appointments, check in for the **assigned** doctor, view queue | `appointment.create`, `appointment.modify`, `queue.consult`, any other doctor |
| patient (no account) | their own appointment/queue status through `/track/<token>` | every staff route; any other patient's token |

---

## 7. Rotating or revoking a passphrase

1. Change `AMSDP_SCENARIO_PASSWORD_<ROLE>` in `.env`.
2. Re-run `--apply --confirm-write` against a **fresh** scratch database (the writer does not overwrite existing
   accounts' hashes — by design, so a re-run cannot silently rewrite history).
3. For a single compromised account, deactivate it through the staff admin surface
   (`PATCH /api/v1/staff/users/{id}` with `status=inactive`), which is audited, and rotate the role variable.

**If a passphrase has been exposed** (pasted into a ticket, committed, screenshotted): treat it as compromised,
rotate it, and record the incident in the audit trail. Do not attempt to edit the audit history — it is
append-only (`.clinerules` §3).

---

## 8. What must never be done

- Never commit `.env`, a `.env.*` other than `.env.example`, or any file holding a passphrase.
- Never print a passphrase — not in a report, a log line, a runbook, a commit message or a chat reply.
- Never reuse a **deployed** demo credential for a synthetic account, or vice versa.
- Never run `--apply` against the Ubuntu demo database or any non-scratch target; the preflight refuses a
  production environment, a non-loopback host and a non-disposable database name, and that refusal is not to be
  worked around with `--allow-host`/`--allow-db`.
- Never add a patient login to make a demonstration easier.

---

## 9. Known limits (recorded, not worked around)

* **No PostgreSQL apply on this host.** The write path is TESTED against an in-memory SQLite scratch database;
  PostgreSQL-specific enforcement (partial unique indexes, `CHECK` constraints) remains **UNVERIFIED** here. See
  the implementation report §7.
* **PostgreSQL enforcement is unproven, not disproven.** The same 31-table schema is created from the product's
  metadata, but SQLite degrades the partial unique indexes, so a PostgreSQL-only constraint cannot fail in this
  window and must not be reported as passing.
* The five roles are those the permission matrix defines for a tenant. `super_admin`/platform roles are
  deliberately **not** seeded: cross-tenant administration is not a tenant journey, and a synthetic dataset must
  not hand one out.


