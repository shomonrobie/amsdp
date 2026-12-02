"""Write the demo dataset into a throwaway SQLite database and report on it.

    python3 backend/seed/demo_scratch_selfcheck.py

Why this exists
---------------
``seed_demo.py`` needs a database, a schema, three test-safety keys and a
demonstration password; the owner's rule is that the live ``amsdp`` and
``amsdp_demo`` databases are never a test target (``.clinerules`` §13.5).  This
tool removes every one of those obstacles *without* touching PostgreSQL: it builds
the product schema from the models into a temporary SQLite file, runs
``seed_demo.seed()`` **twice** against it, and prints
:func:`seed.demo_dataset_report.dataset_report`.

It exits **0** only when the second run created no row and every integrity and
duplicate check is empty; anything else is a non-zero exit with the offending
names printed.  That makes it usable as a pre-deployment gate on a workstation
that cannot reach the Ubuntu database at all.

The demonstration password is a throwaway value generated for this process; it is
never printed, never written to a file and never reused.  Nothing here connects to
a server, so no test-safety key is needed — and the SQLite DSN is refused by
``test_safety`` for the two *delete* operations, which is exactly right.
"""

import os
import sys
import tempfile
import uuid

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

import common.models                                                  # noqa: F401
from common import test_safety
from common.database import Base

try:
    from seed import demo_dataset_report, seed_demo
except ImportError:                                                   # script mode
    import demo_dataset_report
    import seed_demo


def _create_schema(engine):
    """``create_all`` with PostgreSQL-only partial unique indexes degraded.

    SQLite cannot express ``Index(..., postgresql_where=...)``; leaving the unique
    flag on would forbid the two-branch doctor a second branch, so the flag is
    dropped for the duration of the DDL and restored straight after.  This is the
    one reason the SQLite run cannot prove the PostgreSQL constraint.
    """
    restored = []
    for table in Base.metadata.tables.values():
        for index in table.indexes:
            options = getattr(index, "dialect_kwargs", {}) or {}
            if index.unique and any(key.startswith("postgresql") for key in options):
                restored.append((index, index.unique))
                index.unique = False
    try:
        Base.metadata.create_all(engine)
    finally:
        for index, unique in restored:
            index.unique = unique


def _counts(session):
    from common.models import (Appointment, Branch, Doctor, DoctorBranch, Patient,
                               QueueEntry, QueueSequence, Schedule, StaffUser)
    models = (Branch, StaffUser, Doctor, DoctorBranch, Patient, Schedule,
              Appointment, QueueEntry, QueueSequence)
    return {model.__tablename__: session.query(model).count() for model in models}


def run(stream=None):
    stream = stream or sys.stdout
    directory = tempfile.mkdtemp(prefix="amsdp-demo-selfcheck-")
    path = os.path.join(directory, "demo_scratch.db")
    dsn = "sqlite:///" + path.replace("\\", "/")
    described = test_safety.describe(dsn)

    engine = create_engine(dsn)
    _create_schema(engine)
    maker = sessionmaker(bind=engine, expire_on_commit=False)

    os.environ["AMSDP_DATABASE_URL"] = dsn
    os.environ[test_safety.ENV_MODE] = "seed"
    os.environ[test_safety.ENV_TARGET] = described["target"]
    os.environ[test_safety.ENV_CONFIRM] = described["database"]
    # A throwaway demonstration password for this process only.  It is never
    # printed and never written anywhere; the report asserts that every stored
    # hash verifies against it.
    password = f"selfcheck-{uuid.uuid4().hex}"
    os.environ["AMSDP_DEMO_PASSWORD"] = password
    seed_demo.SessionFactory = maker
    seed_demo.BCRYPT_ROUNDS = 4

    print(f"Scratch database: {path}", file=stream)
    print("(temporary; removed by the operating system, never a server database)",
          file=stream)
    seed_demo._utf8_console()
    seed_demo.seed()
    session = maker()
    try:
        first = _counts(session)
    finally:
        session.close()

    seed_demo.seed()
    session = maker()
    try:
        second = _counts(session)
        print(file=stream)
        failures = []
        if first != second:
            failures.append({table: (first[table], second[table])
                             for table in first if first[table] != second[table]})
        report = demo_dataset_report.print_report(session, stream=stream)
        checked = demo_dataset_report.dataset_report(session)
        for name, rows in checked["integrity"].items():
            if rows:
                failures.append({name: rows[:5]})
        for name, rows in checked["duplicates"].items():
            if rows:
                failures.append({name: rows[:5]})
        print(file=stream)
        if failures:
            print("SELF-CHECK FAILED:", file=stream)
            for failure in failures:
                print(f"  {failure}", file=stream)
            return 1
        print("SELF-CHECK PASSED: second run added nothing; no integrity or "
              "duplicate defect.", file=stream)
        return report
    finally:
        session.close()
        engine.dispose()


if __name__ == "__main__":
    sys.exit(run())
