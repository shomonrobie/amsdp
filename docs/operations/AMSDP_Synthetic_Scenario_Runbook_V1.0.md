# AMSDP — Synthetic 90-Day Scenario Runbook V1.0

**Status:** IMPLEMENTED and TESTED against an isolated SQLite scratch database on
the Windows development host. **Not yet executed against PostgreSQL**, and never
against the Ubuntu demo database.
**Owner of the code:** `backend/seed/scenario_spec.py`, `backend/seed/scenario_plan.py`,
`backend/seed/synthetic_scenario.py`.
**Tests:** `backend/tests/test_synthetic_scenario_plan.py`,
`backend/tests/test_synthetic_scenario_writer.py`.
**Date:** 28 November 2026.

---

## 1. What this tool is for

The hackathon requirement is a synthetic appointment ecosystem covering **at least
90 days**, several hospitals/clinics, several branches, several doctors and rooms,
morning/afternoon/evening shifts (including **19:00–23:00**), a **20–30 %
cancellation rate**, and enough same-day queue state to demonstrate waiting,
called, serving, completed and cancelled.

This tool generates exactly that dataset, deterministically, and writes it into a
**disposable** database when — and only when — an operator explicitly says so.

It is **not** a replacement for `backend/seed/seed_demo.py`. `seed_demo.py` keeps
the live demo board alive around *today* for one organization; this tool creates a
90-day, three-tenant dataset with its own ids (`scn-…`). The two can coexist in one
database: they share no primary key, and every row this tool writes is marked
`created_by = scn-seed` / `added_by = scn-seed`.

**What it does not do:** it does not run migrations, does not restart services, does
not delete or reset anything, does not create staff logins (W1.3 is a separate task),
and does not create public queue displays.

---

## 2. The three modes

All commands are run from the `backend/` directory of the repository.

### 2.1 Plan only — no database, no risk

```bash
python -m seed.synthetic_scenario --plan
```

Builds the dataset in memory and prints the validation report. It opens **no**
database connection, so it works on a machine with no PostgreSQL at all. Use it to
review the shape before writing anything, and to regenerate a report for the record:

```bash
python -m seed.synthetic_scenario --plan --anchor 2026-11-28 --json /tmp/scenario-plan.json
```

| Flag | Meaning |
|---|---|
| `--anchor YYYY-MM-DD` | The day the window is anchored on. Default: the facility's operational today (Asia/Dhaka), never the server's UTC date. |
| `--seed N` | Deterministic seed. Default `20261201`. Same seed + same anchor ⇒ byte-identical dataset. |
| `--days N` | Window length. Default `90` (45 past days, the anchor day, 44 future days). A shorter window waives the 90-day acceptance check *and says so*. |
| `--json PATH` | Also write the machine-readable report. |

### 2.2 Apply — writes rows, needs two explicit signals

```bash
# 1. Look at the target first: this prints the resolved host/database (no password)
python -m seed.synthetic_scenario --apply --target "$AMSDP_DATABASE_URL"

# 2. It refuses, and tells you exactly what to type. Then add the flag:
python -m seed.synthetic_scenario --apply --target "$AMSDP_DATABASE_URL" --confirm-write
```

`--apply` is refused (exit code 2) unless **all** of the following hold:

| Check | Behaviour when it fails |
|---|---|
| `AMSDP_ENV` is not `production` | Hard refusal. There is no override. |
| The host is this machine (`127.0.0.1`, `localhost`, `::1`) | Refused unless `--allow-host <exact host>` is passed. |
| The database name matches `scratch`, `test`, `synthetic` or `demo` | Refused unless `--allow-db <exact name>` is passed. |
| `--confirm-write` is present | Refused with the command to re-run. |

The write is **additive and idempotent**:

* a row whose primary key already exists is skipped, never updated and never deleted;
* a queue entry that already exists is skipped **before** the token allocator is
  called, so a second run does not burn a serial;
* there is no `--reset`, no `--truncate` and no `--force`; nothing in the tool can
  remove data. Clearing a scratch database is the operator's own act, outside this
  tool.

### 2.3 Validate — read-only

```bash
python -m seed.synthetic_scenario --validate --target "$AMSDP_DATABASE_URL"
```

Reads the database and compares it with the plan for the same anchor and seed:

* every planned id is present, and no unexpected `scn-` row exists;
* every queue token equals `token_for(doctor_id, serial)` — the canonical
  allocator's own form — and equals the linked appointment's `token_number`;
* no two queue entries share a token for the same doctor and day;
* `queue_sequences.last_value` is at least the highest planned serial per doctor
  and day;
* and it prints the counts by organisation, branch, doctor, date, shift and status
  plus the **realised cancellation percentage**, computed from stored rows.

Exit codes: `0` valid · `1` validation failed (details printed) · `2` refused.

---

## 3. What the dataset contains

| Entity | Count | Notes |
|---|---|---|
| Organizations | 3 | A hospital, a diagnostic clinic, a community health centre — all fictional, all named `(Synthetic)`. |
| Branches | 6 | Two per organization (main + satellite). |
| Floors / departments / rooms | 8 / 13 / 15 | Every room belongs to a branch and a department; one doctor works at two branches. |
| Doctors | 14 | Distinct weekly sessions; a mix of morning, afternoon and **19:00–23:00 evening** chambers. |
| Schedules / sessions | 15 / 48 | One schedule per (doctor, branch); one session per weekday. |
| Patients | 180 | 60 per organization, organisation-local. |
| Appointments | ~5 800 | 90 days, every day populated, **25.0 % cancelled**. |
| Queue entries | ~300 | The anchor day's live queue plus 7 days of completed history plus walk-ins. |

The anchor day alone carries roughly 75 appointments and 40+ queue entries covering
**waiting, called, in_consultation, completed, cancelled and skipped** — the states
the demonstration has to show.

Counts vary slightly with the anchor and the seed; `--plan` prints the exact figures
for the run in front of you.

### 3.1 Every row is provably synthetic

| Marker | Value | Why |
|---|---|---|
| Primary keys | `scn-…` | Identifiable in any dump, and separable from `demo-…` rows and real rows. |
| Patient mobile | `019999` + 5 digits | A reserved synthetic block. **A call to one is a wrong number.** `common/phone.py` accepts the 11-digit form, so the UI behaves normally. |
| Patient address | ends with `(synthetic demo record)` | A row photographed out of context still identifies itself. |
| Patient name | fictional first/last name combinations | No name was taken from a real record. |
| Patient NID / DOB | **absent** | An invented NID or DOB is indistinguishable from a real one; neither is fabricated. |
| Doctor registration | `BMDC-SYN-…` | Cannot be mistaken for a verified BMDC number, though `bmdc_verification_status` is `verified` so the scheduling rules can be exercised. |
| Row marker | `created_by` / `added_by` = `scn-seed` | Bulk identification without parsing ids. |

No real patient data is read, transformed or copied by any part of this tool: the
plan is built entirely from constants in `scenario_spec.py`.

---

## 4. Determinism, and what a different seed changes

* The plan is a pure function of `(anchor, seed, days)`. Nothing reads the clock,
  the network or the database while planning.
* The **seed** changes *which* chamber is busy on which evening and which patients
  book where. It does not change the tenants, branches, doctors, sessions, the
  window, or any invariant.
* The **anchor** moves the window. Re-anchoring an existing database produces a
  *different* dataset; `--validate` will then report missing and unexpected rows.
  That is intended — it is how you notice you are validating against the wrong plan.
* Cancellations are applied as an exact per-organisation-day quota
  (`round(n × 0.25)`), not as a coin flip, so the realised rate sits inside 20–30 %
  every day and not merely on average.

---

## 5. After an apply: what to check

1. The apply printed `VALIDATION PASSED`. If it printed `VALIDATION FAILED`, read the
   JSON it dumped — a mismatch is a real defect, not a cosmetic difference.
2. `--validate` run again on its own returns exit code `0`.
3. The report's `appointments_by_shift` contains `morning`, `afternoon` **and**
   `evening`, and `cancellation_percent` is between 20 and 30.
4. The anchor day's `queue_states` contain all six states.
5. Re-running `--apply` prints `created=0` for every collection.

---

## 6. Troubleshooting

| Symptom | Cause | Action |
|---|---|---|
| `refusing to run: AMSDP_ENV=production` | The environment is production. | Stop. This tool never writes production data. |
| `refusing to write to host …` | The DSN host is not this machine (the Ubuntu demo host is `192.168.68.108`). | Do not override unless the Product Owner has authorised that exact target; writing the demo database is a **separately authorised operator action**. |
| `refusing to write to database 'amsdp'` | The name does not look disposable. | Point the tool at a scratch database (e.g. `amsdp_synthetic`) instead. |
| `token numbering drifted for doctor …` | Something else already queued patients for that doctor on that day, so the allocator issued a higher serial than the plan expects. | Use a fresh scratch database. Do **not** relax `strict_serials` to "make it work" — the printed tokens would then disagree with the queue. |
| `relation "…" does not exist` | The target database has no schema (migrations not applied). | Apply Alembic migrations to the *scratch* database first. This tool never migrates. |
| `--validate` reports `unexpected` rows | The database holds a dataset planned from a different anchor or seed. | Re-run `--validate` with the anchor/seed it was written with, or plan again and accept that it is a different dataset. |

### Clearing a scratch database

The tool will not do it. If a scratch database must be recreated, that is an
operator action against a database the operator owns — for example dropping and
recreating the scratch database with Alembic, outside this tool, and never on the
Ubuntu demo host without explicit owner authorisation.

---

## 7. Known limitations (recorded, not hidden)

1. **Not yet run against PostgreSQL.** All evidence so far comes from an in-memory
   SQLite scratch database built from the product's metadata. PostgreSQL-only
   constraints — `uq_doctor_one_primary`, `uq_session_room_start`,
   `uq_session_doctor_start` — are exercised by the *plan* validator and by the
   existing product tests, but not yet by a real apply. The first PostgreSQL apply is
   a separately authorised step and must be recorded in a report.
   *Environment note (28 Nov 2026):* on this host, port **5433** is closed and port
   **55432** accepts a TCP connection but never completes the PostgreSQL handshake
   (`psycopg2` times out). A forwarder with no live backend looks exactly like this,
   so a socket-level probe is **not** evidence that a database is usable — always
   attempt a real connection before planning an apply.
2. **No staff logins and no queue displays.** W1.3 (demo accounts and role coverage)
   and the display-scope part of W1.1 are not part of this dataset.
3. **No `slot_allocations` rows.** History is inserted as appointments only; the
   seat-allocation table is written by the booking API, not by a seed. Booking into a
   synthetic slot still works because capacity counts appointments by status.
4. **Token prefix is not globally unique across doctors.** The canonical formatter is
   `token_for(doctor_id, serial)` = `T-<doctor_id[:6].upper()>-<serial:03d>`, and every
   synthetic doctor id starts with `scn-dr`, so several doctors can display
   `T-SCN-DR-001` on the same day. Uniqueness is guaranteed per (doctor, day) — the
   product's own guarantee via `queue_sequences` — and configurable numbering is
   MP-11 / W3.4. See finding **F-W1-01** in the implementation report.
5. **`CHECKED_IN` appointments own no queue entry.** That is deliberate: a patient
   checked in at the desk has no token yet, which is the state the queuing service
   moves *out of* when it enqueues them.
