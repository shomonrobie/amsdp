"""MP-14 / MP-15 — no-show grace, late arrival and the cancellation deadline,
end to end against a real database.

What these tests prove (when PostgreSQL is available)
-----------------------------------------------------
* The attendance read answers the indication with the graces that produced it, and
  refuses nothing it should answer: a visit an hour overdue is flagged as a
  **potential** no-show, a checked-in patient is not, and a foreign id is a
  non-disclosing 404.
* Confirming a no-show **before** the grace is refused (422) and changes nothing;
  after it, the confirmation is a human act that records actor, timestamp, reason
  and the grace numbers in the audit trail, and keeps the appointment and its
  queue history (BR §20.4–§20.7).
* A no-show cannot be recorded for a patient who is present (BR §20.3/§20.5).
* With **no** cancellation deadline configured, cancellation behaves exactly as it
  did before this release (BR §19.8), and the audit event records that no deadline
  applied.
* Inside a configured deadline, a receptionist is refused with a sentence naming
  the capability and the cutoff, and the visit is untouched; an administrator
  holding ``appointment.cancel_late`` may cancel, and the audit says it was late
  (BR §19.4).
* Outside the deadline, everyone who could always cancel still can.
* The policy endpoint writes both features, bounds them, and one feature's update
  does not erase another's.

Fixture convention follows ``test_appointment.py``: rows are written straight to
the database and the routes are driven through ``TestClient``.  Appointments are
inserted rather than booked where the fixture needs a **past** instant, because
the booking path (rightly) refuses to book into the past — the feature under test
is what happens to a visit that is already overdue.

**Blocked status.** These tests need PostgreSQL (environment item **B-5**). Where
no database is reachable they fail at fixture setup — they are *not* skipped,
because a skipped test would let the report claim a coverage it does not have.
"""
import copy
import os
import sys
import uuid
from datetime import date, datetime, timedelta

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import pytest
from fastapi.testclient import TestClient

from common.database import SessionFactory
from common.models import Appointment, AuditEvent, Organization
from common.timeutil import operational_now, operational_today

from amsdp_test_support import (ensure_branch, ensure_doctor, ensure_org,
                                ensure_patient, ensure_schedule,
                                ensure_all_day_session, ensure_user, headers,
                                load_app, purge_org)

ORG = "att-org"
ORG_B = "att-org-b"
BR = "att-br"
DOC = "att-doc"
PAT = "att-pat"
PAT_B = "att-pat-b"

RECEPT = "att_reception"
ADMIN = "att_branch_admin"
ORG_ADMIN = "att_org_admin"


def set_policy(**fields):
    with SessionFactory() as session:
        org = session.query(Organization).filter(Organization.id == ORG).first()
        config = dict(org.config or {})
        block = dict(config.get("appointment_config") or {})
        block.update(fields)
        config["appointment_config"] = block
        org.config = config
        session.commit()


def make_appointment(*, start_offset_minutes: int, status: str = "CONFIRMED",
                     patient_id: str = PAT, organization_id: str = ORG,
                     branch_id: str = BR, start_time: str = "09:00") -> str:
    """Insert a visit whose start is *now* plus the offset, and return its id.

    *Now* is the **facility's** wall clock (``operational_now``), because that is
    the clock the service compares against (``attendance.py`` "compare like with
    like").  ``datetime.now()`` is the runner's clock — UTC in CI — so an offset
    of +60 minutes produced a visit six hours in the past as Dhaka reads it, and
    a visit that "has not started" was reported as a potential no-show.
    """
    now = operational_now()
    start = now + timedelta(minutes=start_offset_minutes)
    appointment_id = f"att-{uuid.uuid4().hex[:10]}"
    with SessionFactory() as session:
        session.add(Appointment(
            id=appointment_id, organization_id=organization_id,
            branch_id=branch_id, patient_id=patient_id, doctor_id=DOC,
            appointment_date=start.date(), start_time=start.strftime("%H:%M"),
            serial_number=1, appointment_type="scheduled", booking_source="reception",
            status=status, status_history=[{"from": "", "to": status,
                                            "at": str(datetime.utcnow())}]))
        session.commit()
    return appointment_id


def read_appointment(appointment_id: str) -> Appointment:
    with SessionFactory() as session:
        return session.query(Appointment).filter(
            Appointment.id == appointment_id).first()


def events(appointment_id: str, action: str) -> list:
    with SessionFactory() as session:
        return session.query(AuditEvent).filter(
            AuditEvent.action == action,
            AuditEvent.target_id == appointment_id).all()


@pytest.fixture(scope="module")
def client():
    return TestClient(load_app("appointment"))


@pytest.fixture(scope="module")
def org_client():
    return TestClient(load_app("organization"))


@pytest.fixture(autouse=True)
def _world(client):
    purge_org(ORG)
    purge_org(ORG_B)
    ensure_org(ORG)
    ensure_org(ORG_B)
    ensure_branch(BR, ORG)
    ensure_branch(ORG_B, ORG_B)
    ensure_doctor(DOC, ORG, name="Dr. Attendance", mobile="01700003001")
    ensure_schedule(DOC, ORG, BR, capacity=1)
    ensure_all_day_session(DOC, ORG, BR, capacity=1)
    ensure_patient(PAT, ORG, name="Attendance Patient", mobile="01700003101")
    ensure_patient(PAT_B, ORG_B, name="Foreign Patient", mobile="01700003102")
    ensure_user(RECEPT, "receptionist", ORG, BR)
    ensure_user(ADMIN, "branch_admin", ORG, BR)
    ensure_user(ORG_ADMIN, "org_admin", ORG, BR)
    yield
    purge_org(ORG)
    purge_org(ORG_B)


@pytest.fixture(autouse=True)
def _policy_is_restored():
    """``set_policy`` writes organization state, so a test must not decide what
    the next one reads.

    Without this, ``no_show_grace_minutes=120`` written by one test was still in
    force when a later test asserted the documented default of 15 — the
    ``assert 120 == 15`` that run 65 reported twice.  Snapshot before, restore
    after: the organization row is reference data that ``purge_org`` keeps.
    """
    with SessionFactory() as session:
        org = session.query(Organization).filter(Organization.id == ORG).first()
        saved = copy.deepcopy(org.config) if org is not None else None
    yield
    with SessionFactory() as session:
        org = session.query(Organization).filter(Organization.id == ORG).first()
        if org is not None and saved is not None:
            org.config = copy.deepcopy(saved)
            session.commit()


# ---------------------------------------------------------------------------
# MP-14 — the indication (BR §20.2, §21.2)
# ---------------------------------------------------------------------------

def test_an_hour_overdue_visit_is_flagged_as_a_potential_no_show(client):
    appointment_id = make_appointment(start_offset_minutes=-60)
    response = client.get(f"/api/v1/appointments/{appointment_id}/attendance",
                          headers=headers(RECEPT))
    assert response.status_code == 200, response.json()
    body = response.json()
    assert body["applicable"] is True
    assert body["potential_no_show"] is True
    assert body["late"] is True
    assert body["minutes_overdue"] >= 59
    assert body["no_show_grace_minutes"] == 15
    assert body["inapplicable_reason"] == ""


def test_a_visit_that_has_not_started_is_not_flagged(client):
    appointment_id = make_appointment(start_offset_minutes=60)
    body = client.get(f"/api/v1/appointments/{appointment_id}/attendance",
                      headers=headers(RECEPT)).json()
    assert body["applicable"] is True
    assert body["potential_no_show"] is False
    assert body["late"] is False
    assert body["minutes_overdue"] == 0


def test_a_configured_grace_moves_the_threshold(client):
    set_policy(no_show_grace_minutes=120)
    appointment_id = make_appointment(start_offset_minutes=-60)
    body = client.get(f"/api/v1/appointments/{appointment_id}/attendance",
                      headers=headers(RECEPT)).json()
    assert body["no_show_grace_minutes"] == 120
    assert body["potential_no_show"] is False      # 60 < 120


def test_a_present_patient_is_not_an_indication(client):
    appointment_id = make_appointment(start_offset_minutes=-60,
                                      status="CHECKED_IN")
    body = client.get(f"/api/v1/appointments/{appointment_id}/attendance",
                      headers=headers(RECEPT)).json()
    assert body["applicable"] is False
    assert body["inapplicable_reason"] == "present"


def test_a_foreign_visit_is_a_non_disclosing_404(client):
    appointment_id = make_appointment(start_offset_minutes=-60,
                                      patient_id=PAT_B, organization_id=ORG_B,
                                      branch_id=ORG_B)
    response = client.get(f"/api/v1/appointments/{appointment_id}/attendance",
                          headers=headers(RECEPT))
    assert response.status_code == 404
    assert response.json()["detail"] == "appointment not found"


# ---------------------------------------------------------------------------
# MP-14 — the confirmation (BR §20.4–§20.7)
# ---------------------------------------------------------------------------

def test_a_no_show_cannot_be_confirmed_before_the_grace(client):
    appointment_id = make_appointment(start_offset_minutes=-5)
    response = client.post(f"/api/v1/appointments/{appointment_id}/no-show",
                           json={"reason": "did not arrive"},
                           headers=headers(RECEPT))
    assert response.status_code == 422
    assert response.json()["detail"].startswith("no_show_too_early: ")
    assert read_appointment(appointment_id).status == "CONFIRMED"


def test_a_no_show_confirmed_after_the_grace_is_recorded_with_its_numbers(client):
    appointment_id = make_appointment(start_offset_minutes=-45)
    response = client.post(f"/api/v1/appointments/{appointment_id}/no-show",
                           json={"reason": "did not arrive, three calls unanswered"},
                           headers=headers(RECEPT))
    assert response.status_code == 200, response.json()
    stored = read_appointment(appointment_id)
    assert stored.status == "NO_SHOW"
    # BR §20.7 — the record and its history are kept, not deleted.
    assert stored.status_history
    status_events = events(appointment_id, "appointment.status_change")
    assert len(status_events) == 1
    event = status_events[0]
    assert event.actor_role == "receptionist"
    assert "three calls" in (event.reason or "")
    assert event.after["no_show_grace_minutes"] == 15
    assert event.after["minutes_overdue"] >= 44
    assert event.after["potential_no_show"] is True
    # And the read route reports who confirmed it, from that same history.
    body = client.get(f"/api/v1/appointments/{appointment_id}/attendance",
                      headers=headers(RECEPT)).json()
    assert body["no_show_confirmation"]["actor"]
    assert body["no_show_confirmation"]["at"]


def test_a_no_show_for_a_present_patient_is_refused(client):
    appointment_id = make_appointment(start_offset_minutes=-90,
                                      status="CHECKED_IN")
    response = client.post(f"/api/v1/appointments/{appointment_id}/no-show",
                           json={"reason": "did not arrive"},
                           headers=headers(RECEPT))
    assert response.status_code == 422
    assert response.json()["detail"].startswith("no_show_not_applicable: ")
    assert read_appointment(appointment_id).status == "CHECKED_IN"


def test_a_no_show_without_a_reason_is_refused(client):
    appointment_id = make_appointment(start_offset_minutes=-90)
    response = client.post(f"/api/v1/appointments/{appointment_id}/no-show",
                           json={"reason": ""}, headers=headers(RECEPT))
    assert response.status_code == 422
    assert "reason" in response.json()["detail"]
    assert read_appointment(appointment_id).status == "CONFIRMED"


# ---------------------------------------------------------------------------
# MP-15 — the cancellation deadline (BR §19)
# ---------------------------------------------------------------------------

def cancel(client, appointment_id: str, *, user: str = RECEPT,
           reason: str = "patient requested"):
    return client.post(f"/api/v1/appointments/{appointment_id}/cancel",
                       json={"reason": reason}, headers=headers(user))


def test_with_no_deadline_configured_cancellation_is_unchanged(client):
    """BR §19.8 — the default must not refuse what used to be allowed."""
    appointment_id = make_appointment(start_offset_minutes=30)
    response = cancel(client, appointment_id)
    assert response.status_code == 200, response.json()
    stored = read_appointment(appointment_id)
    assert stored.status == "CANCELLED"
    # BR §19.6 — the record is preserved, not deleted.
    assert stored.status_history
    event = events(appointment_id, "appointment.status_change")[0]
    assert event.after["cancellation_cutoff_minutes"] == 0
    assert event.after["late_cancellation"] is False


def test_outside_the_deadline_a_receptionist_may_still_cancel(client):
    set_policy(cancellation_cutoff_minutes=30)
    appointment_id = make_appointment(start_offset_minutes=120)
    assert cancel(client, appointment_id).status_code == 200


def test_inside_the_deadline_a_receptionist_is_refused(client):
    set_policy(cancellation_cutoff_minutes=60)
    appointment_id = make_appointment(start_offset_minutes=15)
    response = cancel(client, appointment_id)
    assert response.status_code == 403
    detail = response.json()["detail"]
    assert detail.startswith("late_cancellation_requires_capability: ")
    assert "appointment.cancel_late" in detail
    assert "deadline is 60 minute(s)" in detail
    assert read_appointment(appointment_id).status == "CONFIRMED"


def test_inside_the_deadline_an_administrator_may_cancel_and_it_is_audited(client):
    set_policy(cancellation_cutoff_minutes=60)
    appointment_id = make_appointment(start_offset_minutes=15)
    response = cancel(client, appointment_id, user=ADMIN,
                      reason="doctor called away, patient informed")
    assert response.status_code == 200, response.json()
    assert read_appointment(appointment_id).status == "CANCELLED"
    event = events(appointment_id, "appointment.status_change")[0]
    assert event.after["late_cancellation"] is True
    assert event.after["late_capability"] == "appointment.cancel_late"
    assert event.after["cancellation_cutoff_minutes"] == 60
    assert event.actor_role == "branch_admin"


def test_a_cancellation_still_needs_a_reason(client):
    appointment_id = make_appointment(start_offset_minutes=600)
    response = client.post(f"/api/v1/appointments/{appointment_id}/cancel",
                           json={"reason": ""}, headers=headers(RECEPT))
    assert response.status_code == 422
    assert read_appointment(appointment_id).status == "CONFIRMED"


# ---------------------------------------------------------------------------
# The policy surface for both features
# ---------------------------------------------------------------------------

def test_the_policy_endpoint_publishes_and_bounds_both_features(org_client):
    view = org_client.get(f"/api/v1/orgs/{ORG}/appointment-config",
                          headers=headers(ORG_ADMIN)).json()
    assert view["attendance"]["no_show_grace_minutes"] == 15
    assert view["attendance"]["late_grace_minutes"] == 0
    assert view["cancellation"]["cutoff_minutes"] == 0
    over = org_client.put(
        f"/api/v1/orgs/{ORG}/appointment-config",
        json={"no_show_grace_minutes": 9999}, headers=headers(ORG_ADMIN))
    assert over.status_code == 422
    assert "between 0 and 240" in over.json()["detail"]
    bad = org_client.put(
        f"/api/v1/orgs/{ORG}/appointment-config",
        json={"cancellation_cutoff_minutes": 99999}, headers=headers(ORG_ADMIN))
    assert bad.status_code == 422


def test_one_feature_update_does_not_erase_another(org_client):
    assert org_client.put(
        f"/api/v1/orgs/{ORG}/appointment-config",
        json={"no_show_grace_minutes": 40, "late_grace_minutes": 5,
              "cancellation_cutoff_minutes": 90},
        headers=headers(ORG_ADMIN)).status_code == 200
    assert org_client.put(
        f"/api/v1/orgs/{ORG}/appointment-config",
        json={"unscheduled_daily_limit": 9},
        headers=headers(ORG_ADMIN)).status_code == 200
    view = org_client.get(f"/api/v1/orgs/{ORG}/appointment-config",
                          headers=headers(ORG_ADMIN)).json()
    assert view["attendance"]["no_show_grace_minutes"] == 40
    assert view["attendance"]["late_grace_minutes"] == 5
    assert view["cancellation"]["cutoff_minutes"] == 90
    assert view["unscheduled_daily_limit"] == 9


def test_the_policy_endpoint_still_requires_org_manage(org_client):
    for user in (RECEPT, ADMIN):
        response = org_client.put(
            f"/api/v1/orgs/{ORG}/appointment-config",
            json={"cancellation_cutoff_minutes": 60}, headers=headers(user))
        assert response.status_code == 403, user
