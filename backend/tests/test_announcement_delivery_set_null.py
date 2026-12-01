"""O-MP33-7 — a delivery outlives its queue entry, against PostgreSQL.

``tests/test_announcement_delivery_reference_contract.py`` proves the model, the
migration and the readers *say* the right thing. A source-level guard cannot
prove that PostgreSQL clears the reference instead of refusing the delete, that
the row is still there afterwards, or that the doctor gets the same 404 when
there is no doctor left to scope against. These five tests do, on a real
database:

* deleting a queue entry leaves its delivery row, with a NULL reference and its
  organization and ``call_event_id`` untouched;
* ``purge_org`` — the suite's own cleanup, which knows nothing about
  announcements — now succeeds and preserves the history it used to block;
* a doctor receives the non-disclosing **404** once the entry is gone, and the
  row stays ``requested`` (nothing is settled on an unscoped guess);
* a receptionist can still settle that row, and the response reports the
  reference as ``null``;
* the migration's downgrade refusal fires while a NULL reference exists, and the
  live catalogue really carries ``SET NULL`` (so CI's ``alembic upgrade head``
  applied this revision).

**Disposable database only.** These tests create and delete rows in a throwaway
organization. They are never pointed at ``amsdp`` or ``amsdp_demo``
(``.clinerules`` §13.5): where no database is reachable they fail at setup — they
are *not* skipped, because a skipped test would let a report claim a coverage it
does not have. That is why the module is unexecuted on the Windows workstation
and runs on CI, which owns the PostgreSQL service. Reference rows
(organization, branch, doctor, staff users) are **kept**: ``audit_events``
references them and the trail is append-only, so they are never deleted here.
"""

import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from fastapi.testclient import TestClient

from common.database import SessionFactory
from common.models import (QueueAnnouncementDelivery, QueueEntry,
                           StaffDoctorAssignment)

import amsdp_test_support as support

MIGRATION = os.path.join(os.path.dirname(__file__), "..", "alembic", "versions",
                         "c9a2f4b8d1e7_announcement_delivery_entry_set_null.py")


@pytest.fixture(scope="module")
def client():
    return TestClient(support.load_app("queuing"))


def _migration_module():
    """The revision module, loaded by path (it defines metadata only)."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("_omp33_migration", MIGRATION)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _seed():
    """One throwaway organization with a desk user and an assigned doctor."""
    org = support.uniq("omp33-org")
    rows = {"org": org, "branch": support.uniq("omp33-br"),
            "doctor": support.uniq("omp33-doc"),
            "receptionist": support.uniq("omp33-desk"),
            "doctor_user": support.uniq("omp33-docu")}
    support.ensure_org(org)
    support.ensure_branch(rows["branch"], org)
    support.ensure_doctor(rows["doctor"], org)
    support.ensure_user(rows["receptionist"], "receptionist", org, rows["branch"])
    doctor_user_id = support.ensure_user(rows["doctor_user"], "doctor", org,
                                         rows["branch"])
    with SessionFactory() as session:
        session.add(StaffDoctorAssignment(id=support.uniq("omp33-asg"),
                                          staff_user_id=doctor_user_id,
                                          doctor_id=rows["doctor"],
                                          organization_id=org,
                                          status="active"))
        session.commit()
    return rows


def _announced_entry(client, rows) -> dict:
    """Enqueue a walk-in, call it, and claim the announcement as the desk user."""
    patient = support.ensure_patient(support.uniq("omp33-pat"), rows["org"])
    desk = support.headers(rows["receptionist"])
    created = client.post("/api/v1/queue/enqueue", headers=desk,
                          json={"doctor_id": rows["doctor"], "patient_id": patient,
                                "entry_source": "walk_in"})
    assert created.status_code in (200, 201), created.text
    entry_id = created.json()["id"]

    called = client.patch(f"/api/v1/queue/{entry_id}", headers=desk,
                          json={"action": "call"})
    assert called.status_code == 200, called.text
    event_id = called.json()["call_event_id"]

    claim = client.post(f"/api/v1/queue/{entry_id}/announcement", headers=desk,
                        json={"event_id": event_id, "language": "bn",
                              "voice_pack_id": "platform.bn.draft.v1",
                              "voice_pack_version": 1, "transport": "prerecorded"})
    assert claim.status_code == 201, claim.text
    assert claim.json()["claimed"] is True, claim.text
    return {"entry_id": entry_id, "event_id": event_id,
            "delivery_id": claim.json()["delivery_id"], "desk": desk}


def _delivery(delivery_id: str) -> dict | None:
    """The stored row, read back from the database."""
    with SessionFactory() as session:
        row = session.query(QueueAnnouncementDelivery).filter(
            QueueAnnouncementDelivery.id == delivery_id).first()
        if row is None:
            return None
        return {"id": row.id, "entry_id": row.queue_entry_id,
                "event_id": row.call_event_id, "org": row.organization_id,
                "branch": row.branch_id, "status": row.status}


def _delete_entry(entry_id: str) -> None:
    """Delete one queue entry, exactly as a purge or a retention pass would."""
    with SessionFactory() as session:
        session.query(QueueEntry).filter(QueueEntry.id == entry_id).delete(
            synchronize_session=False)
        session.commit()


def _teardown(rows) -> None:
    """Remove the business rows this module created, child first.

    Reference rows are kept on purpose — ``audit_events`` points at the
    organization and the branch, and the trail is append-only.
    """
    with SessionFactory() as session:
        session.query(QueueAnnouncementDelivery).filter(
            QueueAnnouncementDelivery.organization_id == rows["org"]).delete(
            synchronize_session=False)
        session.query(StaffDoctorAssignment).filter(
            StaffDoctorAssignment.organization_id == rows["org"]).delete(
            synchronize_session=False)
        session.query(QueueEntry).filter(
            QueueEntry.organization_id == rows["org"]).delete(
            synchronize_session=False)
        session.commit()


# ---------------------------------------------------------------------------
# The behaviour the decision exists for
# ---------------------------------------------------------------------------

def test_a_delivery_survives_the_deletion_of_its_entry(client):
    """The record of "this call was announced" outlives the call."""
    rows = _seed()
    try:
        announced = _announced_entry(client, rows)
        before = _delivery(announced["delivery_id"])
        assert before is not None
        assert before["entry_id"] == announced["entry_id"]

        _delete_entry(announced["entry_id"])

        after = _delivery(announced["delivery_id"])
        assert after is not None, (
            "the delivery row went with the entry: the announcement history is "
            "exactly the record O-MP33-7 preserves")
        assert after["entry_id"] is None, "the reference was not cleared"
        assert after["event_id"] == before["event_id"]
        assert after["org"] == rows["org"]
        assert after["branch"] == rows["branch"]
        assert after["status"] == "requested"
    finally:
        _teardown(rows)


def test_purge_org_keeps_the_announcement_record(client):
    """The suite's own cleanup used to be blocked by this reference."""
    rows = _seed()
    try:
        announced = _announced_entry(client, rows)
        support.purge_org(rows["org"])
        with SessionFactory() as session:
            assert session.query(QueueEntry).filter(
                QueueEntry.organization_id == rows["org"]).count() == 0, (
                "purge_org did not remove the entry")
        after = _delivery(announced["delivery_id"])
        assert after is not None, (
            "purge_org took the announcement history with the entry")
        assert after["entry_id"] is None
        assert after["org"] == rows["org"]
    finally:
        _teardown(rows)


def test_the_doctor_gets_the_non_disclosing_404_once_the_entry_is_gone(client):
    """There is no doctor left to scope against, so the answer is a 404.

    Never a 403 (that would disclose the row) and never a settlement on an
    unscoped guess.
    """
    rows = _seed()
    try:
        announced = _announced_entry(client, rows)
        _delete_entry(announced["entry_id"])
        reported = client.post(
            f"/api/v1/queue/announcements/{announced['delivery_id']}/outcome",
            headers=support.headers(rows["doctor_user"]),
            json={"outcome": "completed", "reason": ""})
        assert reported.status_code == 404, reported.text
        assert reported.json()["detail"] == "announcement delivery not found"
        assert _delivery(announced["delivery_id"])["status"] == "requested", (
            "an unresolvable delivery must not be settled on a guess")
    finally:
        _teardown(rows)


def test_a_desk_user_can_still_settle_the_surviving_record(client):
    """The row stays usable: the operator who can see the branch can settle it."""
    rows = _seed()
    try:
        announced = _announced_entry(client, rows)
        _delete_entry(announced["entry_id"])
        reported = client.post(
            f"/api/v1/queue/announcements/{announced['delivery_id']}/outcome",
            headers=announced["desk"],
            json={"outcome": "completed", "reason": "entry deleted afterwards"})
        assert reported.status_code == 200, reported.text
        body = reported.json()
        assert body["status"] == "completed"
        assert body["queue_entry_id"] is None
        assert _delivery(announced["delivery_id"])["status"] == "completed"
    finally:
        _teardown(rows)


# ---------------------------------------------------------------------------
# The schema, read from the live catalogue
# ---------------------------------------------------------------------------

def test_the_live_catalogue_carries_set_null():
    """CI runs ``alembic upgrade head`` before pytest: this proves it landed."""
    from common.database import engine
    migration = _migration_module()
    with engine.connect() as connection:
        name, rule = migration._foreign_key(connection)
        assert name, "the foreign key on queue_entry_id is missing entirely"
        assert rule == migration.SET_NULL, (
            f"{name} still refuses the delete (confdeltype={rule!r}); the "
            "migration did not reach this database")
        assert migration._column_is_not_null(connection) is False


def test_the_downgrade_refuses_while_a_null_reference_exists(client):
    """Approval condition 5, against a real orphan row."""
    rows = _seed()
    try:
        announced = _announced_entry(client, rows)
        _delete_entry(announced["entry_id"])
        from common.database import engine
        migration = _migration_module()
        with engine.connect() as connection:
            with pytest.raises(RuntimeError) as refused:
                migration._refuse_if_orphans(connection)
        assert "refusing to downgrade" in str(refused.value)
        # ...and the refusal changed nothing.
        assert _delivery(announced["delivery_id"])["entry_id"] is None
        with engine.connect() as connection:
            assert migration._column_is_not_null(connection) is False
    finally:
        _teardown(rows)

