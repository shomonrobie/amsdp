"""MP-13 / BR §22 — controlled overbooking, end to end against a real database.

What these tests prove (when PostgreSQL is available)
-----------------------------------------------------
* The capacity guard is unchanged for everyone who has not enabled overbooking:
  the second booking into a one-seat slot is still a ``slot_full`` 422, with the
  same message the browser already maps.
* An administrator holding ``appointment.overbook`` may seat one further patient,
  and the appointment records ``is_overbook`` plus the reason it was asked for.
* That act leaves exactly one ``appointment.overbooked`` audit event carrying the
  actor, the reason, the capacity that was full (``before``) and the seat that was
  used against the allowance (``after``).
* The allowance is **bounded**: the next patient is refused with
  ``overbook_limit``, and nothing is written.
* It is **authorised**: without the capability the answer is 403 before any
  database work, and without a reason it is 422.
* It is **scoped** (BR §22.3): disabled, wrong doctor, wrong branch and wrong date
  each answer the §22.8 refusal that names the reason.
* It is **consistent** (BR §17.4): rescheduling and transferring into a full slot
  obey the same rule — refused by default, allowed with the same capability and
  allowance.
* It is **tenant-safe** (BR §22.7): another organization's doctor is a
  non-disclosing 404, and its policy cannot be reached through this one.
* It is **concurrency-safe** (BR §23.7): two simultaneous overbooking requests for
  the last surplus seat cannot both succeed.
* The policy endpoint is administrative: ``org.manage`` only, bounded by the
  platform ceiling, validated against this tenant's own doctors and branches, and
  a later edit of the *unscheduled* policy does not erase the overbooking policy.

Fixture convention follows ``test_appointment.py``: rows are written straight to
the database and the routes are driven through ``TestClient``, because the
acceptance criteria are about what the server stores and answers.

**Blocked status.** These tests need PostgreSQL (environment item **B-5**). Where
no database is reachable they fail at fixture setup — they are *not* skipped,
because a skipped test would let the report claim a coverage it does not have.
"""
import copy
import os
import sys
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import pytest
from fastapi.testclient import TestClient

from common.database import SessionFactory
from common.models import Appointment, AuditEvent, Organization

from amsdp_test_support import (ensure_all_day_session, ensure_branch,
                                ensure_doctor, ensure_org, ensure_patient,
                                ensure_schedule, ensure_user, headers,
                                load_app, purge_org)

ORG = "ovb-org"
ORG_B = "ovb-org-b"
BR = "ovb-br"
BR_2 = "ovb-br-2"
DOC = "ovb-doc"
DOC_2 = "ovb-doc-2"
DOC_B = "ovb-doc-b"
PAT = "ovb-pat-1"
PAT_2 = "ovb-pat-2"
PAT_3 = "ovb-pat-3"
PAT_B = "ovb-pat-b"

RECEPT = "ovb_reception"
ADMIN = "ovb_branch_admin"
ORG_ADMIN = "ovb_org_admin"

#: A date far enough out that no fixture collides with "today" arithmetic.  The
#: published session covers every weekday, so the day of the week does not matter.
DAY = "2031-06-02"
#: The single published window the slots are charged to.
TIME = "09:00"


def set_policy(org_id: str = ORG, **fields):
    """Write overbooking keys into the organization's ``appointment_config``.

    Written straight to the row (not through the endpoint) so a booking test is
    about the booking path; the endpoint has its own tests below.
    """
    with SessionFactory() as session:
        org = session.query(Organization).filter(
            Organization.id == org_id).first()
        config = dict(org.config or {})
        block = dict(config.get("appointment_config") or {})
        block.update(fields)
        config["appointment_config"] = block
        org.config = config
        session.commit()


def enabled(allowance: int = 1, org_id: str = ORG, **scope):
    """Enable overbooking for the test organization, boundedly."""
    set_policy(org_id, overbooking_enabled=True,
               overbooking_allowance=allowance, **scope)


def booking(patient_id: str = PAT, doctor_id: str = DOC, *,
            user: str = RECEPT, day: str = DAY, time: str = TIME,
            overbook: bool = False, reason: str = "",
            appointment_type: str = "scheduled") -> dict:
    return {"patient_id": patient_id, "doctor_id": doctor_id,
            "appointment_date": day, "start_time": time,
            "booking_source": "reception",
            "appointment_type": appointment_type,
            "override_overbook": overbook, "override_reason": reason}


def book(client, patient_id: str = PAT, *, user: str = RECEPT,
         doctor_id: str = DOC, overbook: bool = False,
         reason: str = "patient travelled from Faridpur, clinically urgent",
         day: str = DAY, time: str = TIME):
    return client.post("/api/v1/appointments",
                       json=booking(patient_id, doctor_id, user=user, day=day,
                                    time=time, overbook=overbook,
                                    reason=reason),
                       headers=headers(user))


def appointments_for(patient_id: str) -> list:
    with SessionFactory() as session:
        return session.query(Appointment).filter(
            Appointment.patient_id == patient_id).all()


def overbook_events(appointment_id: str) -> list:
    with SessionFactory() as session:
        return session.query(AuditEvent).filter(
            AuditEvent.action == "appointment.overbooked",
            AuditEvent.target_id == appointment_id).all()


@pytest.fixture(scope="module")
def client():
    return TestClient(load_app("appointment"))


@pytest.fixture(scope="module")
def org_client():
    return TestClient(load_app("organization"))


@pytest.fixture(autouse=True)
def _world(client):
    """Fresh, isolated world for each test: one doctor, one published seat."""
    purge_org(ORG)
    purge_org(ORG_B)
    ensure_org(ORG)
    ensure_org(ORG_B)
    ensure_branch(BR, ORG)
    ensure_branch(BR_2, ORG)
    ensure_branch(ORG_B, ORG_B)
    ensure_doctor(DOC, ORG, name="Dr. Overbook", mobile="01700002001")
    ensure_doctor(DOC_2, ORG, name="Dr. Second", mobile="01700002002")
    ensure_doctor(DOC_B, ORG_B, name="Dr. Foreign", mobile="01700002003")
    # Capacity 1 per 15-minute slot: the second patient is one too many, which is
    # exactly the condition an allowance is asked to relieve.
    ensure_schedule(DOC, ORG, BR, capacity=1)
    ensure_all_day_session(DOC, ORG, BR, capacity=1)
    ensure_schedule(DOC_2, ORG, BR, capacity=1)
    ensure_all_day_session(DOC_2, ORG, BR, capacity=1)
    ensure_schedule(DOC_B, ORG_B, ORG_B, capacity=1)
    ensure_all_day_session(DOC_B, ORG_B, ORG_B, capacity=1)
    for patient, org, mobile in ((PAT, ORG, "01700002101"),
                                 (PAT_2, ORG, "01700002102"),
                                 (PAT_3, ORG, "01700002103"),
                                 (PAT_B, ORG_B, "01700002104")):
        ensure_patient(patient, org, name=patient, mobile=mobile)
    ensure_user(RECEPT, "receptionist", ORG, BR)
    ensure_user(ADMIN, "branch_admin", ORG, BR)
    ensure_user(ORG_ADMIN, "org_admin", ORG, BR)
    yield
    purge_org(ORG)
    purge_org(ORG_B)


def _configs(org_ids):
    """Snapshot ``organization.config`` for the named organizations."""
    with SessionFactory() as session:
        return {
            org_id: copy.deepcopy(getattr(
                session.query(Organization).filter(
                    Organization.id == org_id).first(), "config", None))
            for org_id in org_ids}


@pytest.fixture(autouse=True)
def _policy_is_restored():
    """The overbooking block is organization state, so a test must not decide
    what the next one reads.

    ``set_policy`` *merges* its fields into the existing block, so a scope
    written by one test stayed in force for every test after it.  That is run
    65's ``overbooking_not_in_scope: … not permitted for this doctor`` on tests
    that had configured a branch or a date scope, the ``422`` where an in-window
    override expected ``201``, and the ceiling test finding overbooking already
    enabled.  Snapshot before, restore after: the organization row is reference
    data that ``purge_org`` keeps.
    """
    saved = _configs((ORG, ORG_B))
    yield
    with SessionFactory() as session:
        for org_id, config in saved.items():
            org = session.query(Organization).filter(
                Organization.id == org_id).first()
            if org is not None and config is not None:
                org.config = copy.deepcopy(config)
        session.commit()


# ---------------------------------------------------------------------------
# The default: unchanged capacity behaviour (requirement 6)
# ---------------------------------------------------------------------------

def test_a_second_booking_into_a_one_seat_slot_is_refused(client):
    assert book(client, PAT).status_code == 201
    refused = book(client, PAT_2)
    assert refused.status_code == 422
    detail = refused.json()["detail"]
    assert detail.startswith("slot_full: ")
    assert "capacity 1" in detail
    assert len(appointments_for(PAT_2)) == 0        # nothing was written


def test_asking_for_an_override_does_not_work_when_it_is_disabled(client):
    """BR §22.1/§22.8 — disabled by default, refused with an explanation."""
    assert book(client, PAT).status_code == 201
    refused = book(client, PAT_2, user=ADMIN, overbook=True)
    assert refused.status_code == 422
    assert refused.json()["detail"].startswith("overbooking_disabled: ")
    assert len(appointments_for(PAT_2)) == 0


def test_a_disabled_policy_still_uses_the_normal_refusal_for_a_normal_request(client):
    enabled(allowance=2)
    assert book(client, PAT).status_code == 201
    # No override asked for: the allowance must not be spent silently.
    refused = book(client, PAT_2)
    assert refused.status_code == 422
    assert refused.json()["detail"].startswith("slot_full: ")


# ---------------------------------------------------------------------------
# The authorised exception (BR §22.4/§22.5/§22.6)
# ---------------------------------------------------------------------------

def test_an_authorised_override_seats_one_further_patient(client):
    enabled(allowance=1)
    assert book(client, PAT).status_code == 201
    allowed = book(client, PAT_2, user=ADMIN, overbook=True)
    assert allowed.status_code == 201, allowed.json()
    body = allowed.json()
    assert body["is_overbook"] is True
    assert body["overbook_reason"].startswith("patient travelled")
    stored = appointments_for(PAT_2)
    assert len(stored) == 1
    assert stored[0].is_overbook is True
    assert stored[0].overbook_reason


def test_the_override_leaves_one_audit_event_with_actor_reason_and_numbers(client):
    enabled(allowance=1)
    first = book(client, PAT).json()
    second = book(client, PAT_2, user=ADMIN, overbook=True).json()
    events = overbook_events(second["id"])
    assert len(events) == 1
    event = events[0]
    assert event.actor_id                       # who
    assert event.actor_role == "branch_admin"
    assert "travelled" in (event.reason or "")
    assert event.before["normal_capacity"] == 1
    assert event.before["booked"] == 1
    assert event.before["allowance"] == 1
    assert event.after["seat"] == 2
    assert event.after["extra_used"] == 1
    assert event.after["allowance_remaining"] == 0
    assert event.after["path"] == "create"
    # The normal booking, by contrast, leaves no overbooking event.
    assert overbook_events(first["id"]) == []


def test_the_bounded_allowance_cannot_be_exceeded(client):
    enabled(allowance=1)
    assert book(client, PAT).status_code == 201
    assert book(client, PAT_2, user=ADMIN, overbook=True).status_code == 201
    refused = book(client, PAT_3, user=ADMIN, overbook=True)
    assert refused.status_code == 422
    detail = refused.json()["detail"]
    assert detail.startswith("overbook_limit: ")
    assert "allowance of 1" in detail
    assert len(appointments_for(PAT_3)) == 0


def test_a_wider_allowance_seats_exactly_that_many_more(client):
    enabled(allowance=2)
    assert book(client, PAT).status_code == 201
    assert book(client, PAT_2, user=ADMIN, overbook=True).status_code == 201
    assert book(client, PAT_3, user=ADMIN, overbook=True).status_code == 201
    ensure_patient("ovb-pat-4", ORG, name="pat4", mobile="01700002105")
    refused = book(client, "ovb-pat-4", user=ADMIN, overbook=True)
    assert refused.status_code == 422
    assert refused.json()["detail"].startswith("overbook_limit: ")


# ---------------------------------------------------------------------------
# Not authorised, not reasoned, not scoped (BR §22.3/§22.4/§22.5/§22.8)
# ---------------------------------------------------------------------------

def test_the_front_desk_cannot_override_capacity(client):
    """The role that books is the role that may not overbook (BR §22.4)."""
    enabled(allowance=2)
    assert book(client, PAT).status_code == 201
    refused = book(client, PAT_2, user=RECEPT, overbook=True)
    assert refused.status_code == 403
    assert "appointment.overbook" in refused.json()["detail"]
    assert len(appointments_for(PAT_2)) == 0


@pytest.mark.parametrize("reason", ["", "  ", "no"])
def test_an_override_without_a_usable_reason_is_refused(client, reason):
    enabled(allowance=2)
    assert book(client, PAT).status_code == 201
    refused = book(client, PAT_2, user=ADMIN, overbook=True, reason=reason)
    assert refused.status_code == 422
    assert "reason required" in refused.json()["detail"]
    assert len(appointments_for(PAT_2)) == 0


def test_an_override_outside_the_doctor_scope_is_refused(client):
    enabled(allowance=1, overbooking_doctor_ids=[DOC_2])
    assert book(client, PAT).status_code == 201
    refused = book(client, PAT_2, user=ADMIN, overbook=True)
    assert refused.status_code == 422
    assert refused.json()["detail"].startswith("overbooking_not_in_scope: ")
    assert "this doctor" in refused.json()["detail"]


def test_an_override_outside_the_branch_scope_is_refused(client):
    enabled(allowance=1, overbooking_branch_id=BR_2)
    assert book(client, PAT).status_code == 201
    refused = book(client, PAT_2, user=ADMIN, overbook=True)
    assert refused.status_code == 422
    detail = refused.json()["detail"]
    assert detail.startswith("overbooking_not_in_scope: ")
    assert "this branch" in detail


def test_an_override_outside_the_date_window_is_refused(client):
    enabled(allowance=1, overbooking_date_from="2031-06-01",
            overbooking_date_to="2031-06-01")
    assert book(client, PAT).status_code == 201
    refused = book(client, PAT_2, user=ADMIN, overbook=True)
    assert refused.status_code == 422
    detail = refused.json()["detail"]
    assert detail.startswith("overbooking_not_in_scope: ")
    assert "this date" in detail


def test_an_override_inside_the_date_window_is_allowed(client):
    enabled(allowance=1, overbooking_date_from=DAY, overbooking_date_to=DAY)
    assert book(client, PAT).status_code == 201
    assert book(client, PAT_2, user=ADMIN, overbook=True).status_code == 201


# ---------------------------------------------------------------------------
# Consistency: reschedule and transfer obey the same rule (BR §17.4, §22)
# ---------------------------------------------------------------------------

def _appointment_at(client, patient_id: str, time: str,
                    doctor_id: str = DOC) -> dict:
    created = book(client, patient_id, time=time, doctor_id=doctor_id)
    assert created.status_code == 201, created.json()
    return created.json()


def test_a_reschedule_into_a_full_slot_is_refused_by_default(client):
    _appointment_at(client, PAT, "09:00")          # fills 09:00
    moving = _appointment_at(client, PAT_2, "10:00")
    refused = client.post(f"/api/v1/appointments/{moving['id']}/reschedule",
                          json={"new_date": DAY, "new_start_time": "09:00",
                                "reason": "patient asked"},
                          headers=headers(RECEPT))
    assert refused.status_code == 422
    assert refused.json()["detail"].startswith("slot_full: ")


def test_a_reschedule_with_an_authorised_override_is_allowed(client):
    enabled(allowance=1)
    _appointment_at(client, PAT, "09:00")
    moving = _appointment_at(client, PAT_2, "10:00")
    moved = client.post(f"/api/v1/appointments/{moving['id']}/reschedule",
                        json={"new_date": DAY, "new_start_time": "09:00",
                              "reason": "patient travelled from Faridpur",
                              "override_overbook": True},
                        headers=headers(ADMIN))
    assert moved.status_code == 200, moved.json()
    new = moved.json()["new_appointment"]
    assert new["is_overbook"] is True
    events = overbook_events(new["id"])
    assert len(events) == 1
    assert events[0].after["path"] == "reschedule"
    assert events[0].after["seat"] == 2


def test_a_reschedule_override_needs_the_capability(client):
    enabled(allowance=1)
    _appointment_at(client, PAT, "09:00")
    moving = _appointment_at(client, PAT_2, "10:00")
    refused = client.post(f"/api/v1/appointments/{moving['id']}/reschedule",
                          json={"new_date": DAY, "new_start_time": "09:00",
                                "reason": "patient asked",
                                "override_overbook": True},
                          headers=headers(RECEPT))
    assert refused.status_code == 403
    # The visit is still where it was — nothing was half-moved.
    with SessionFactory() as session:
        still = session.query(Appointment).filter(
            Appointment.id == moving["id"]).first()
        assert still.status == "BOOKED"


def test_a_transfer_into_a_full_slot_is_refused_by_default(client):
    _appointment_at(client, PAT, "09:00")             # fills DOC 09:00
    moving = _appointment_at(client, PAT_2, "09:00", DOC_2)  # DOC_2's own seat
    refused = client.post(f"/api/v1/appointments/{moving['id']}/transfer",
                          json={"new_doctor_id": DOC, "new_branch_id": BR,
                                "new_date": DAY, "new_start_time": "09:00",
                                "reason": "doctor on leave"},
                          headers=headers(ADMIN))
    assert refused.status_code == 422
    assert refused.json()["detail"].startswith("slot_full: ")


def test_a_transfer_with_an_authorised_override_is_allowed(client):
    """BR §17.4: the destination needs capacity *unless authorized overbooking*."""
    enabled(allowance=1)
    # The second patient is booked into DOC_2, so DOC's 09:00 stays the full one.
    _appointment_at(client, PAT, "09:00")
    moving = _appointment_at(client, PAT_2, "09:00", DOC_2)
    transferred = client.post(f"/api/v1/appointments/{moving['id']}/transfer",
                              json={"new_doctor_id": DOC, "new_branch_id": BR,
                                    "new_date": DAY, "new_start_time": "09:00",
                                    "reason": "doctor on leave, urgent",
                                    "override_overbook": True},
                              headers=headers(ADMIN))
    assert transferred.status_code == 200, transferred.json()
    with SessionFactory() as session:
        new = session.query(Appointment).filter(
            Appointment.id == transferred.json()["new_appointment_id"]).first()
        assert new.is_overbook is True
        assert new.doctor_id == DOC
    assert len(overbook_events(transferred.json()["new_appointment_id"])) == 1


# ---------------------------------------------------------------------------
# Concurrency (BR §22.7, §23.7) and tenant isolation
# ---------------------------------------------------------------------------

def _day():
    from datetime import datetime
    return datetime.strptime(DAY, "%Y-%m-%d").date()


def test_two_simultaneous_overbookings_cannot_both_take_the_last_surplus_seat(client):
    """capacity 1 + allowance 1 = two seats.  Two racing requests, one seat."""
    enabled(allowance=1)
    assert book(client, PAT).status_code == 201        # seat 1 is taken
    ensure_patient("ovb-pat-5", ORG, name="pat5", mobile="01700002106")
    ensure_patient("ovb-pat-6", ORG, name="pat6", mobile="01700002107")
    payloads = [booking("ovb-pat-5", DOC, overbook=True,
                        reason="urgent transfer from another clinic"),
                booking("ovb-pat-6", DOC, overbook=True,
                        reason="urgent transfer from another clinic")]
    with ThreadPoolExecutor(max_workers=2) as pool:
        first, second = list(pool.map(
            lambda item: client.post("/api/v1/appointments", json=item,
                                     headers=headers(ADMIN)), payloads))
    codes = sorted([first.status_code, second.status_code])
    assert codes == [201, 422], (first.json(), second.json())
    refused = first if first.status_code == 422 else second
    detail = refused.json()["detail"]
    assert (detail.startswith("overbook_limit: ")
            or detail.startswith("slot_full: "))
    with SessionFactory() as session:
        seats = session.query(Appointment).filter(
            Appointment.doctor_id == DOC,
            Appointment.appointment_date == _day()).count()
    assert seats == 2            # capacity 1 + allowance 1 — never three


def test_another_organizations_doctor_cannot_be_overbooked(client):
    """BR §22.7 — overbooking cannot bypass tenant isolation."""
    enabled(allowance=5)
    refused = book(client, PAT, user=ADMIN, overbook=True, doctor_id=DOC_B,
                   reason="urgent, from a partner clinic")
    assert refused.status_code == 404
    assert len(appointments_for(PAT)) == 0


def test_another_organizations_policy_is_not_reachable(org_client):
    enabled(allowance=1)
    response = org_client.get(f"/api/v1/orgs/{ORG_B}/appointment-config",
                              headers=headers(ORG_ADMIN))
    assert response.status_code == 404
    assert response.json()["detail"] == "organization not found"


def test_a_policy_write_cannot_scope_another_organizations_doctor(org_client):
    response = org_client.put(
        f"/api/v1/orgs/{ORG}/appointment-config",
        json={"overbooking_enabled": True, "overbooking_doctor_ids": [DOC_B]},
        headers=headers(ORG_ADMIN))
    assert response.status_code == 422
    assert "unknown doctor" in response.json()["detail"]


# ---------------------------------------------------------------------------
# The policy surface (BR §22.2): administrative, bounded, tenant-scoped
# ---------------------------------------------------------------------------

def test_the_policy_endpoint_requires_org_manage(org_client):
    for user in (RECEPT, ADMIN):
        response = org_client.put(
            f"/api/v1/orgs/{ORG}/appointment-config",
            json={"overbooking_enabled": True}, headers=headers(user))
        assert response.status_code == 403, user


def test_the_policy_endpoint_publishes_the_platform_ceiling(org_client):
    response = org_client.get(f"/api/v1/orgs/{ORG}/appointment-config",
                              headers=headers(ORG_ADMIN))
    assert response.status_code == 200
    body = response.json()
    assert body["overbooking"]["enabled"] is False       # disabled by default
    assert body["overbooking"]["max_allowance"] == 5


def test_the_policy_endpoint_rejects_an_allowance_above_the_ceiling(org_client):
    response = org_client.put(
        f"/api/v1/orgs/{ORG}/appointment-config",
        json={"overbooking_enabled": True, "overbooking_allowance": 6},
        headers=headers(ORG_ADMIN))
    assert response.status_code == 422
    assert "between 1 and 5" in response.json()["detail"]


def test_the_policy_endpoint_rejects_an_unreadable_date_bound(org_client):
    response = org_client.put(
        f"/api/v1/orgs/{ORG}/appointment-config",
        json={"overbooking_enabled": True,
              "overbooking_date_from": "02/06/2031"},
        headers=headers(ORG_ADMIN))
    assert response.status_code == 422
    assert "YYYY-MM-DD" in response.json()["detail"]


def test_the_policy_endpoint_rejects_a_reversed_date_window(org_client):
    response = org_client.put(
        f"/api/v1/orgs/{ORG}/appointment-config",
        json={"overbooking_enabled": True,
              "overbooking_date_from": "2031-06-10",
              "overbooking_date_to": "2031-06-01"},
        headers=headers(ORG_ADMIN))
    assert response.status_code == 422
    assert "must not be after" in response.json()["detail"]


def test_the_policy_endpoint_is_audited_with_before_and_after(org_client):
    response = org_client.put(
        f"/api/v1/orgs/{ORG}/appointment-config",
        json={"overbooking_enabled": True, "overbooking_allowance": 2},
        headers=headers(ORG_ADMIN))
    assert response.status_code == 200, response.json()
    with SessionFactory() as session:
        event = session.query(AuditEvent).filter(
            AuditEvent.action == "appointment_config.updated",
            AuditEvent.organization_id == ORG).order_by(
            AuditEvent.timestamp.desc()).first()
    assert event is not None
    assert event.before["overbooking"]["enabled"] is False
    assert event.after["overbooking"]["enabled"] is True
    assert event.after["overbooking"]["allowance"] == 2
    assert "overbooking" in (event.reason or "")


def test_changing_the_unscheduled_limit_does_not_erase_the_overbooking_policy(
        org_client):
    """The merge hazard: one policy block, two features."""
    assert org_client.put(
        f"/api/v1/orgs/{ORG}/appointment-config",
        json={"overbooking_enabled": True, "overbooking_allowance": 3},
        headers=headers(ORG_ADMIN)).status_code == 200
    assert org_client.put(
        f"/api/v1/orgs/{ORG}/appointment-config",
        json={"unscheduled_daily_limit": 7},
        headers=headers(ORG_ADMIN)).status_code == 200
    view = org_client.get(f"/api/v1/orgs/{ORG}/appointment-config",
                          headers=headers(ORG_ADMIN)).json()
    assert view["overbooking"]["enabled"] is True
    assert view["overbooking"]["allowance"] == 3
    assert view["unscheduled_daily_limit"] == 7


def test_the_policy_written_through_the_endpoint_is_the_one_booking_obeys(
        client, org_client):
    assert org_client.put(
        f"/api/v1/orgs/{ORG}/appointment-config",
        json={"overbooking_enabled": True, "overbooking_allowance": 1},
        headers=headers(ORG_ADMIN)).status_code == 200
    assert book(client, PAT).status_code == 201
    assert book(client, PAT_2, user=ADMIN, overbook=True).status_code == 201
    refused = book(client, PAT_3, user=ADMIN, overbook=True)
    assert refused.status_code == 422
    assert refused.json()["detail"].startswith("overbook_limit: ")


def test_disabling_the_policy_stops_the_override_even_with_the_capability(
        client, org_client):
    enabled(allowance=2)
    assert book(client, PAT).status_code == 201
    assert org_client.put(
        f"/api/v1/orgs/{ORG}/appointment-config",
        json={"overbooking_enabled": False},
        headers=headers(ORG_ADMIN)).status_code == 200
    refused = book(client, PAT_2, user=ADMIN, overbook=True)
    assert refused.status_code == 422
    assert refused.json()["detail"].startswith("overbooking_disabled: ")
