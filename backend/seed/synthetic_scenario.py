"""Synthetic 90-day scenario tool: plan, write, validate — W1.2 (the writer).

Three modes, one file, and no destructive path anywhere in it:

``--plan``      build the dataset in memory and print the validation report.  No
                database connection is made, no environment variable is required,
                and nothing on disk changes unless ``--json`` names a file.
``--apply``     write the plan into the target database.  Requires
                ``--confirm-write`` and a *scratch* target: the preflight refuses
                production, refuses an unknown host and refuses a database whose
                name is not obviously disposable.  The write is additive and
                idempotent — re-running it creates nothing, changes nothing and
                burns no token serial.
``--validate``  read the database and report whether it holds the plan this tool
                would write, including every queue token.  Read-only.

Safety rules this module obeys (programme §0.3, ``.clinerules`` §3)
------------------------------------------------------------------
* **No ``DELETE``, no ``TRUNCATE``, no ``DROP``.**  Not behind a flag, not in a
  reset helper — the tool has no destructive path at all, which is why the
  programme's "do not include destructive reset/truncate behaviour in the default
  path" needs no exception here.  A guard test scans this file for those verbs.
* **Never production.**  ``AMSDP_ENV=production`` is refused before the DSN is
  parsed; a non-loopback host is refused unless ``--allow-host`` names it exactly;
  a database name without ``scratch|test|synthetic|demo`` is refused unless
  ``--allow-db`` names it exactly.
* **Never a token invented here.**  Every queue token comes from
  ``common.queue_tokens.allocate_daily_token``.  The plan's expected serial is
  compared against the allocator's answer and a mismatch aborts the run — the tool
  would rather write nothing than a dataset whose printed tokens disagree with the
  queue.
* **No credential is printed.**  :func:`preflight` redacts the password before
  building the target description, and no report contains a DSN.
"""

import argparse
import json
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from sqlalchemy.engine import make_url                           # noqa: E402

from common import database                                      # noqa: E402
from common import test_safety                                    # noqa: E402
from common.models import (                                      # noqa: E402
    Appointment, Branch, Doctor, DoctorBranch, FacilityDepartment, FacilityFloor,
    FacilityRoom, Organization, Patient, QueueDisplay, QueueDisplayDoctor,
    QueueEntry, QueueSequence, Schedule, ScheduleSession,
    StaffDoctorAssignment, StaffUser,
)
from common.queue_tokens import allocate_daily_token             # noqa: E402
from common.timeutil import operational_today                    # noqa: E402

try:                                                             # noqa: E402
    from seed import scenario_plan as planner
    from seed import scenario_spec as spec
except ImportError:                                              # script mode
    import scenario_plan as planner
    import scenario_spec as spec


class ScenarioError(RuntimeError):
    """The request is refused — the message says what to change."""


#: A database name must look disposable to be written to without an override.
DISPOSABLE_DB_PATTERN = re.compile(r"(scratch|test|synthetic|demo)", re.IGNORECASE)

#: Hosts that mean "this machine".  ``""`` covers a unix socket / local default.
LOOPBACK_HOSTS = frozenset({"127.0.0.1", "localhost", "::1", ""})

#: The model inserted for each plan collection, in dependency order.
INSERT_ORDER = (
    ("organizations", Organization),
    ("branches", Branch),
    ("floors", FacilityFloor),
    ("departments", FacilityDepartment),
    ("rooms", FacilityRoom),
    ("doctors", Doctor),
    ("doctor_branches", DoctorBranch),
    ("schedules", Schedule),
    ("sessions", ScheduleSession),
    ("patients", Patient),
    # W1.1 close-out / W1.3 — staff before displays, because a board records its
    # creator, and displays before appointments only for readability: nothing in
    # the appointment tree depends on them.
    ("staff_users", StaffUser),
    ("staff_doctor_assignments", StaffDoctorAssignment),
    ("queue_displays", QueueDisplay),
    ("appointments", Appointment),
)

#: Collections written only when a passphrase source is available.
STAFF_COLLECTIONS = ("staff_users", "staff_doctor_assignments")

#: The bcrypt hash prefix a stored credential must carry.  A row that does not
#: match is a plaintext (or foreign-algorithm) password and is reported, never
#: silently accepted.
BCRYPT_PREFIXES = ("$2a$", "$2b$", "$2y$")

#: bcrypt cost factor.  12 is the deployment default; a test that writes the whole
#: dataset lowers it rather than spending a minute hashing synthetic accounts.  The
#: *format* of the hash is what the dataset check asserts, and it does not change.
BCRYPT_ROUNDS = 12

#: Columns that hold a date (ISO string in the plan, ``date`` in the model).
DATE_FIELDS = ("effective_from", "effective_to", "appointment_date", "date")


def preflight(dsn=None, *, allow_host=None, allow_db=None, env=None):
    """Vet the write target and describe it.  Raises :class:`ScenarioError`.

    Returns ``{"dialect", "host", "port", "database", "target", "sqlite"}`` — a
    description safe to print, because the password never enters it.
    """
    env = os.environ if env is None else env
    if str(env.get("AMSDP_ENV", "")).lower() == "production":
        raise ScenarioError(
            "refusing to run: AMSDP_ENV=production. This tool writes synthetic demo "
            "rows and must never touch a production deployment.")
    dsn = dsn or env.get("AMSDP_DATABASE_URL") or getattr(
        database, "DATABASE_URL", None)
    if not dsn:
        raise ScenarioError(
            "no database URL: set AMSDP_DATABASE_URL (see .env.example) or pass "
            "--target with an explicit DSN.")
    url = make_url(dsn)
    if url.drivername.startswith("sqlite"):
        return {"dialect": "sqlite", "host": "", "port": None,
                "database": url.database or ":memory:", "sqlite": True,
                "target": f"sqlite:{url.database or ':memory:'}"}
    if not url.drivername.startswith("postgresql"):
        raise ScenarioError(f"refusing an unrecognised dialect {url.drivername!r}; "
                            "this tool writes PostgreSQL (or SQLite scratch) only")
    host = url.host or ""
    if host not in LOOPBACK_HOSTS and host != allow_host:
        raise ScenarioError(
            f"refusing to write to host {host!r}: it is not this machine. Pass "
            f"--allow-host {host} if that target really is a disposable scratch "
            "database.")
    name = url.database or ""
    if not DISPOSABLE_DB_PATTERN.search(name) and name != allow_db:
        raise ScenarioError(
            f"refusing to write to database {name!r}: its name does not look "
            "disposable (expected scratch|test|synthetic|demo). Pass "
            f"--allow-db {name} if that database really is disposable.")
    return {"dialect": "postgresql", "host": host, "port": url.port,
            "database": name, "sqlite": False,
            "target": f"postgresql://{url.username or ''}@{host}:{url.port or 5432}"
                      f"/{name}"}


# ---------------------------------------------------------------------------
# Writing
# ---------------------------------------------------------------------------

def _coerce(row):
    """Plan row → model kwargs: ISO dates become ``date`` objects."""
    from datetime import date as _date
    values = {}
    for key, value in row.items():
        if key in DATE_FIELDS and isinstance(value, str):
            values[key] = _date.fromisoformat(value)
        else:
            values[key] = value
    return values


def _ensure(session, model, row):
    """Insert ``row`` unless its primary key is already present.

    Returns ``True`` when a row was created.  Existing rows are never modified: an
    operator who edited a synthetic row by hand keeps their edit, and a re-run
    cannot silently rewrite history.
    """
    if session.get(model, row["id"]) is not None:
        return False
    session.add(model(**_coerce(row)))
    return True


def _hash_password(password):
    """bcrypt-hash a demo passphrase.  The plaintext never leaves this call."""
    import bcrypt

    if not password:
        raise ScenarioError("refusing to create a staff account with an empty "
                            "password")
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt(rounds=BCRYPT_ROUNDS)).decode()


def password_resolver_from_env(env=None):
    """Return ``resolve(role, username) -> password`` backed by the environment.

    The convention is one passphrase per role, with a single shared fallback:

    ``AMSDP_SCENARIO_PASSWORD_ORG_ADMIN``, ``..._BRANCH_ADMIN``, ``..._RECEPTIONIST``,
    ``..._ASSISTANT``, ``..._DOCTOR``, else ``AMSDP_SCENARIO_PASSWORD``.

    Neither the value nor the variable's value is ever printed by this module —
    only the *name* of the variable a caller should set.  That is why a synthetic
    account can be created without a credential entering a report, a log or the
    repository.
    """
    env = os.environ if env is None else env

    def resolve(role, username):
        for key in (f"AMSDP_SCENARIO_PASSWORD_{str(role).upper()}",
                    "AMSDP_SCENARIO_PASSWORD"):
            value = env.get(key)
            if value:
                return value
        raise ScenarioError(
            f"no passphrase configured for the synthetic {role} account "
            f"'{username}': set AMSDP_SCENARIO_PASSWORD_{str(role).upper()} (or a "
            "shared AMSDP_SCENARIO_PASSWORD) in the gitignored .env — credentials "
            "are never committed.  Pass --skip-staff to write the dataset without "
            "the staff accounts.")

    return resolve


def _ensure_staff(session, row, password_resolver, *, skip_staff=False):
    """Insert a staff account with a hash from *password_resolver*.

    Deliberately separate from :func:`_ensure`: the plan row carries no
    ``password_hash`` (a plan is printable), so the column is filled here, from a
    source the caller supplies.  With ``skip_staff`` the account is not written at
    all and the report says so.
    """
    if skip_staff:
        return False
    if session.get(StaffUser, row["id"]) is not None:
        return False
    if password_resolver is None:
        raise ScenarioError(
            f"refusing to create synthetic staff account {row['username']!r} "
            "without a passphrase source")
    password = password_resolver(row["role"], row["username"])
    session.add(StaffUser(password_hash=_hash_password(password), **_coerce(row)))
    return True


def _write_display_memberships(plan, session):
    """Insert the doctors-scope membership rows.

    ``queue_display_doctors`` is keyed by ``(display_id, doctor_id)`` with no
    surrogate id, so it cannot go through :func:`_ensure`'s primary-key test.
    """
    created = existing = 0
    for row in plan["queue_display_doctors"]:
        key = (row["display_id"], row["doctor_id"])
        if session.get(QueueDisplayDoctor, key) is not None:
            existing += 1
            continue
        session.add(QueueDisplayDoctor(display_id=row["display_id"],
                                       doctor_id=row["doctor_id"]))
        created += 1
    return created, existing


def write_plan(plan, session, *, strict_serials=True, password_resolver=None,
               skip_staff=False):
    """Write ``plan`` through the product's models; return a count report.

    Idempotent by primary key: a second run creates nothing, leaves every token
    untouched and does not advance a single ``queue_sequences`` row, because a
    serial is only allocated for an entry that does not exist yet.

    ``password_resolver`` supplies the passphrase for each synthetic staff account
    (see :func:`password_resolver_from_env`); with ``skip_staff`` no account, no
    assignment and no ``created_by`` link is written, so the dataset can be built
    by an operator who has not configured a passphrase.
    """
    created = {}
    for collection, model in INSERT_ORDER:
        rows = plan[collection]
        if collection == "staff_users":
            made = sum(1 for row in rows
                       if _ensure_staff(session, row, password_resolver,
                                        skip_staff=skip_staff))
        elif collection == "queue_displays" and skip_staff:
            made = sum(1 for row in rows
                       if _ensure(session, model, {**row, "created_by": None}))
        elif skip_staff and collection == "staff_doctor_assignments":
            made = 0
        else:
            made = sum(1 for row in rows if _ensure(session, model, row))
        created[collection] = {"planned": len(rows), "created": made,
                               "existing": len(rows) - made}
        if skip_staff and collection in STAFF_COLLECTIONS:
            created[collection]["skipped"] = True
    # Appointments must be visible to the queue-entry insert (FK + token_number).
    session.flush()

    memberships, membership_skipped = _write_display_memberships(plan, session)
    created["queue_display_doctors"] = {
        "planned": len(plan["queue_display_doctors"]),
        "created": memberships, "existing": membership_skipped}

    tokens, skipped, mismatches = 0, 0, []
    for entry in sorted(plan["queue_entries"],
                        key=lambda e: (e["doctor_id"], e["date"], e["serial"])):
        if session.get(QueueEntry, entry["id"]) is not None:
            skipped += 1
            continue
        day = _coerce({"date": entry["date"]})["date"]
        serial, token = allocate_daily_token(session, entry["doctor_id"], day)
        if serial != entry["serial"]:
            mismatches.append({"entry": entry["id"], "planned": entry["serial"],
                               "allocated": serial})
            if strict_serials:
                raise ScenarioError(
                    f"token numbering drifted for doctor {entry['doctor_id']} on "
                    f"{entry['date']}: the plan expects serial {entry['serial']} but "
                    f"the canonical allocator issued {serial}. Something else has "
                    "already queued patients for this doctor that day; use a fresh "
                    "scratch database rather than writing a dataset whose tokens "
                    "disagree with the queue.")
            token = planner.token_for(entry["doctor_id"], serial)
        session.add(QueueEntry(
            id=entry["id"],
            organization_id=entry["organization_id"],
            branch_id=entry["branch_id"],
            doctor_id=entry["doctor_id"],
            date=day,
            position=entry["position"],
            token=token,
            patient_id=entry["patient_id"],
            appointment_id=entry["appointment_id"],
            entry_source=entry["entry_source"],
            status=entry["status"],
            status_history=entry["status_history"],
            position_history=entry["position_history"],
            notes=entry["notes"],
            added_by=entry["added_by"],
        ))
        if entry["appointment_id"]:
            appointment = session.get(Appointment, entry["appointment_id"])
            if appointment is not None and appointment.token_number != token:
                appointment.token_number = token
        tokens += 1

    created["queue_entries"] = {"planned": len(plan["queue_entries"]),
                                "created": tokens, "existing": skipped,
                                "serial_mismatches": len(mismatches)}
    session.commit()
    return created


# ---------------------------------------------------------------------------
# Validation (read-only)
# ---------------------------------------------------------------------------

def _scenario_ids(session, model):
    """Every primary key of ``model`` that belongs to this dataset."""
    return {row[0] for row in
            session.query(model.id).filter(model.id.like(f"{spec.ID_PREFIX}%")).all()}


def validate_dataset(plan, session):
    """Compare the database with the plan.  Read-only; never writes a row.

    The comparison is scoped by the ``scn-`` id prefix, so a database that also
    holds demo or real rows is judged only on the synthetic dataset.
    """
    report = {"ok": True, "collections": {}, "token_mismatches": [],
              "appointment_token_mismatches": [], "duplicate_tokens": [],
              "sequence_mismatches": []}

    for collection, model in INSERT_ORDER:
        planned = {row["id"] for row in plan[collection]}
        present = _scenario_ids(session, model)
        missing = sorted(planned - present)
        unexpected = sorted(present - planned)
        report["collections"][collection] = {
            "planned": len(planned),
            "in_database": len(present),
            "missing": len(missing),
            "unexpected": len(unexpected),
            "missing_examples": missing[:5],
            "unexpected_examples": unexpected[:5],
        }
        if missing or unexpected:
            report["ok"] = False

    # --- synthetic accounts and display membership (W1.1 close-out / W1.3) ---
    report["unsafe_password_hashes"] = []
    report["display_membership"] = {}
    for row in session.query(StaffUser).filter(
            StaffUser.id.like(f"{spec.ID_PREFIX}%")).all():
        if not str(row.password_hash or "").startswith(BCRYPT_PREFIXES):
            report["unsafe_password_hashes"].append(row.id)
    if report["unsafe_password_hashes"]:
        report["ok"] = False
    planned_pairs = {(row["display_id"], row["doctor_id"])
                     for row in plan["queue_display_doctors"]}
    stored_pairs = {(row.display_id, row.doctor_id) for row in
                    session.query(QueueDisplayDoctor).filter(
                        QueueDisplayDoctor.display_id.like(
                            f"{spec.ID_PREFIX}%")).all()}
    missing_pairs = sorted(planned_pairs - stored_pairs)
    unexpected_pairs = sorted(stored_pairs - planned_pairs)
    report["display_membership"] = {
        "planned": len(planned_pairs), "in_database": len(stored_pairs),
        "missing": missing_pairs, "unexpected": unexpected_pairs}
    if missing_pairs or unexpected_pairs:
        report["ok"] = False

    planned_entries = {entry["id"]: entry for entry in plan["queue_entries"]}
    if planned_entries:
        rows = session.query(QueueEntry).filter(
            QueueEntry.id.like(f"{spec.ID_PREFIX}%")).all()
        by_id = {row.id: row for row in rows}
        seen = {}
        for entry_id, entry in planned_entries.items():
            row = by_id.get(entry_id)
            if row is None:
                continue                     # already reported as missing
            if row.token != entry["expected_token"]:
                report["token_mismatches"].append(
                    {"entry": entry_id, "in_database": row.token,
                     "expected": entry["expected_token"]})
            key = (row.doctor_id, row.date, row.token)
            if key in seen:
                report["duplicate_tokens"].append(
                    {"entry": entry_id, "also": seen[key], "token": row.token})
            seen[key] = entry_id
            if entry["appointment_id"]:
                appointment = session.get(Appointment, entry["appointment_id"])
                if appointment is not None and appointment.token_number != row.token:
                    report["appointment_token_mismatches"].append(
                        {"appointment": entry["appointment_id"],
                         "in_database": appointment.token_number,
                         "queue_token": row.token})
        if (report["token_mismatches"] or report["duplicate_tokens"]
                or report["appointment_token_mismatches"]):
            report["ok"] = False

        expected_serials = {}
        for entry in plan["queue_entries"]:
            key = (entry["doctor_id"], entry["date"])
            expected_serials[key] = max(expected_serials.get(key, 0), entry["serial"])
        for (doctor_id, day), expected in sorted(expected_serials.items()):
            row = session.get(QueueSequence,
                              (doctor_id, _coerce({"date": day})["date"]))
            actual = row.last_value if row is not None else 0
            if actual < expected:
                report["sequence_mismatches"].append(
                    {"doctor_id": doctor_id, "date": day, "expected": expected,
                     "in_database": actual})
        if report["sequence_mismatches"]:
            report["ok"] = False
    return report


def dataset_report(session):
    """Counts and the realised cancellation rate, read back from the database.

    This is the W1.2 validation report: by organisation, branch, doctor, date,
    shift and status, plus the cancellation percentage — derived from stored rows,
    not from the plan, so it can contradict the plan and be believed.
    """
    rows = session.query(Appointment).filter(
        Appointment.id.like(f"{spec.ID_PREFIX}%")).all()
    total = len(rows)
    cancelled = sum(1 for row in rows if row.status == "CANCELLED")
    by_org, by_branch, by_doctor, by_date, by_shift, by_status = {}, {}, {}, {}, {}, {}
    for row in rows:
        for counter, key in ((by_org, row.organization_id),
                             (by_branch, row.branch_id),
                             (by_doctor, row.doctor_id),
                             (by_date, row.appointment_date.isoformat()),
                             (by_shift, planner.shift_of(row.start_time or "00:00")),
                             (by_status, row.status)):
            counter[key] = counter.get(key, 0) + 1
    queue_rows = session.query(QueueEntry).filter(
        QueueEntry.id.like(f"{spec.ID_PREFIX}%")).all()
    queue_by_status = {}
    for row in queue_rows:
        queue_by_status[row.status] = queue_by_status.get(row.status, 0) + 1
    staff_rows = session.query(StaffUser).filter(
        StaffUser.id.like(f"{spec.ID_PREFIX}%")).all()
    staff_by_role = {}
    for row in staff_rows:
        staff_by_role[row.role] = staff_by_role.get(row.role, 0) + 1
    display_rows = session.query(QueueDisplay).filter(
        QueueDisplay.id.like(f"{spec.ID_PREFIX}%")).all()
    display_by_scope, display_by_language = {}, {}
    for row in display_rows:
        display_by_scope[row.scope_type] = display_by_scope.get(row.scope_type, 0) + 1
        display_by_language[row.language] = display_by_language.get(row.language, 0) + 1
    percent = round(100.0 * cancelled / total, 2) if total else 0.0
    low, high = spec.CANCELLATION_BAND
    return {
        "scenario_id": spec.SCENARIO_ID,
        "scenario_version": spec.SCENARIO_VERSION,
        "total_appointments": total,
        "cancelled_appointments": cancelled,
        "cancellation_percent": percent,
        "cancellation_within_band": 100.0 * low <= percent <= 100.0 * high,
        "appointments_by_organisation": by_org,
        "appointments_by_branch": by_branch,
        "appointments_by_doctor": by_doctor,
        "appointments_by_date": by_date,
        "appointments_by_shift": by_shift,
        "appointments_by_status": by_status,
        "queue_entries_total": len(queue_rows),
        "queue_entries_by_status": queue_by_status,
        "staff_users_total": len(staff_rows),
        "staff_by_role": staff_by_role,
        "queue_displays_total": len(display_rows),
        "display_scopes": display_by_scope,
        "display_languages": display_by_language,
        "entities": {name: len(_scenario_ids(session, model))
                     for name, model in INSERT_ORDER},
    }


# ---------------------------------------------------------------------------
# Command line
# ---------------------------------------------------------------------------

def _print_report(summary, title):
    """Print the counts a human needs to judge the dataset (never a secret)."""
    print(f"\n{title}")
    print("-" * len(title))
    print(f"  scenario         {summary['scenario_id']} v{summary['scenario_version']}")
    if summary.get("start_date"):
        print(f"  window           {summary['start_date']} .. {summary['end_date']}"
              f"  ({summary['days']} days, anchor {summary['anchor_date']})")
    print(f"  appointments     {summary['total_appointments']}  "
          f"(cancelled {summary['cancelled_appointments']} = "
          f"{summary['cancellation_percent']}%, "
          f"within 20-30% band: {summary['cancellation_within_band']})")
    print(f"  queue entries    {summary['queue_entries_total']}")
    if summary.get("staff_users_total") is not None:
        roles = summary.get("staff_by_role") or {}
        print(f"  staff accounts   {summary['staff_users_total']}  ("
              + ", ".join(f"{role}={count}" for role, count in sorted(roles.items()))
              + ")")
    if summary.get("queue_displays_total") is not None:
        scopes = summary.get("display_scopes") or {}
        languages = summary.get("display_languages") or {}
        print(f"  queue displays   {summary['queue_displays_total']}  (scopes: "
              + ", ".join(f"{name}={count}" for name, count in sorted(scopes.items()))
              + "; languages: "
              + ", ".join(f"{name}={count}"
                          for name, count in sorted(languages.items())) + ")")
    entities = summary.get("entities") or {}
    if entities:
        print("  entities         " + ", ".join(
            f"{name}={count}" for name, count in entities.items()))
    for label, key in (("by organisation", "appointments_by_organisation"),
                       ("by branch", "appointments_by_branch"),
                       ("by shift", "appointments_by_shift"),
                       ("by status", "appointments_by_status"),
                       ("queue states", "queue_entries_by_status")):
        values = summary.get(key) or {}
        if values:
            print(f"  {label:<16} " + ", ".join(
                f"{name}={count}" for name, count in sorted(values.items())))
    anchor = summary.get("anchor_day")
    if anchor:
        print(f"  anchor day       {anchor['appointments']} appointment(s), "
              f"{anchor['queue_entries']} queue entr(ies), states: "
              f"{', '.join(anchor['queue_states'])}")


def _parser():
    parser = argparse.ArgumentParser(
        prog="synthetic_scenario",
        description="AMSDP 90-day synthetic demo dataset: plan it, write it to a "
                    "scratch database, or validate one that already holds it.",
        epilog="Safe commands: "
               "`python -m seed.synthetic_scenario --plan` (no database), "
               "`--apply --confirm-write` (scratch database only), "
               "`--validate` (read-only). See "
               "docs/operations/AMSDP_Synthetic_Scenario_Runbook_V1.0.md.")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--plan", action="store_true",
                      help="build the dataset in memory and print the report "
                           "(the default; opens no database connection)")
    mode.add_argument("--apply", action="store_true",
                      help="write the dataset into a scratch database "
                           "(needs --confirm-write)")
    mode.add_argument("--validate", action="store_true",
                      help="read a database and compare it with the plan (read-only)")
    parser.add_argument("--anchor",
                        help="anchor date YYYY-MM-DD (default: the facility's "
                             "operational today)")
    parser.add_argument("--seed", type=int, default=spec.DEFAULT_SEED,
                        help=f"deterministic seed (default {spec.DEFAULT_SEED})")
    parser.add_argument("--days", type=int, default=spec.DEFAULT_DAYS,
                        help=f"window length in days (default {spec.DEFAULT_DAYS}); "
                             "a shorter window waives the 90-day acceptance check")
    parser.add_argument("--target",
                        help="explicit DSN (default: AMSDP_DATABASE_URL)")
    parser.add_argument("--confirm-write", action="store_true",
                        help="required by --apply: acknowledge that rows will be "
                             "written into the target database")
    parser.add_argument("--allow-host",
                        help="exact non-loopback host to permit (disposable scratch "
                             "databases only)")
    parser.add_argument("--allow-db",
                        help="exact non-disposable database name to permit")
    parser.add_argument("--skip-staff", action="store_true",
                        help="write the dataset without the synthetic staff "
                             "accounts, their doctor assignments and the display "
                             "creator link (use when no passphrase is configured)")
    parser.add_argument("--json", metavar="PATH",
                        help="also write the machine-readable report to PATH")
    return parser


def main(argv=None):
    """CLI entry point.  Returns the process exit code (0 ok, 1 invalid, 2 refused)."""
    from datetime import date as _date

    args = _parser().parse_args(argv)
    anchor = _date.fromisoformat(args.anchor) if args.anchor else operational_today()
    plan = planner.build_plan(anchor, seed=args.seed, days=args.days)
    minimum_days = None if args.days == spec.DEFAULT_DAYS else 0

    problems = planner.validate_plan(plan, minimum_days=minimum_days)
    if problems:
        print(f"REFUSING: the plan violates {len(problems)} invariant(s):")
        for problem in problems[:20]:
            print(f"  - {problem}")
        if len(problems) > 20:
            print(f"  ... and {len(problems) - 20} more")
        return 2

    summary = planner.summarise(plan)
    payload = {"mode": "plan", "plan_summary": summary, "plan_violations": []}

    if not (args.apply or args.validate):
        _print_report(summary, "Synthetic scenario plan (no database was touched)")
        print("\n  no rows written. Use --apply --confirm-write to write this plan "
              "into a scratch database.")
        _write_json(args.json, payload)
        return 0

    try:
        target = preflight(args.target, allow_host=args.allow_host,
                           allow_db=args.allow_db)
    except ScenarioError as error:
        print(f"REFUSING: {error}")
        return 2

    if args.apply and not args.confirm_write:
        print("REFUSING: --apply writes rows into a database and needs "
              "--confirm-write.\n"
              f"  target: {target['target']}\n"
              "  re-run the same command with --confirm-write once you are sure that "
              "target is disposable.")
        return 2

    if args.apply:
        # F-4 / approval A-3: *in addition to* preflight() above, never instead
        # of it.  preflight() judges the target by name (a heuristic with a
        # copy-pasteable override); this asks for the three-key confirmation that
        # names the same target twice.  write_plan() itself is unchanged, so the
        # writer's own tests keep their behaviour (plan §5.4).
        try:
            confirmed = test_safety.require("seed", target=args.target)
        except test_safety.TargetRefused as error:
            print(f"REFUSING: {error}\n"
                  f"  target: {target['target']}\n"
                  "  nothing was written. See .env.example for the three keys.")
            return 2
        print(f"Seed target confirmed: {confirmed['target']}")

    session = database.SessionFactory()
    try:
        if args.apply:
            resolver = None
            if not args.skip_staff:
                resolver = password_resolver_from_env()
                # Resolve every passphrase *before* the first row is written, so a
                # missing variable refuses the run instead of half-seeding it.
                try:
                    for role in sorted({row["role"] for row in plan["staff_users"]}):
                        resolver(role, next(row["username"]
                                            for row in plan["staff_users"]
                                            if row["role"] == role))
                except ScenarioError as error:
                    print(f"REFUSING: {error}")
                    return 2
            print(f"Writing the synthetic scenario into {target['target']}")
            created = write_plan(plan, session, password_resolver=resolver,
                                 skip_staff=args.skip_staff)
            payload["mode"] = "apply"
            payload["created"] = created
            for collection, counts in created.items():
                print(f"  {collection:<16} planned={counts['planned']:<6} "
                      f"created={counts['created']:<6} existing={counts['existing']}")
        check = validate_dataset(plan, session)
        report = dataset_report(session)
        payload["dataset_validation"] = check
        payload["dataset_report"] = report
        _print_report(report, f"Dataset in {target['target']}")
        if check["ok"]:
            print("\n  VALIDATION PASSED: the database holds exactly the planned "
                  "dataset and every token matches the canonical allocator.")
            _write_json(args.json, payload)
            return 0
        print("\n  VALIDATION FAILED:")
        print(json.dumps({key: value for key, value in check.items()
                          if value not in (True, [], {})}, indent=2))
        _write_json(args.json, payload)
        return 1
    finally:
        session.close()


def _write_json(path, payload):
    if not path:
        return
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(payload, handle, indent=2, sort_keys=True, default=str)
    print(f"\n  machine-readable report written to {path}")


if __name__ == "__main__":
    sys.exit(main())
