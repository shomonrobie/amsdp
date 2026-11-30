"""Queue-entry payload: ``include_doctor_name`` (2026-11-30).

The product-owner decision *Include Doctor's Name in Queue Announcements*
supersedes OD-3 / ANN-007. The queuing service resolves the organization/branch
policy server-side and publishes the outcome on **every** queue entry, so a
browser composes the announcement from the entry instead of deciding it:

``include_doctor_name``     whether this entry's announcement may say the name
``doctor_name_policy_source``  ``branch`` | ``organization`` | ``platform`` | ``default``

What these tests protect:

* an upgraded installation stays silent (default **off**),
* the published value follows the same precedence the resolver defines,
* a request body can never switch a name on,
* every entry of a page carries the field — not just the ones that were created
  by the same code path.

The administration API is covered in
``backend/organization/tests/test_doctor_name_announcement_api.py`` and the
resolver in ``backend/tests/test_doctor_name_announcement_policy.py``.
"""

import pytest
from fastapi.testclient import TestClient

from amsdp_test_support import (db_session, ensure_branch, ensure_doctor,
                                ensure_org, ensure_patient, ensure_user,
                                headers, load_app, uniq)
from common.config import (DOCTOR_NAME_ANNOUNCEMENT_CONFIG_KEY,
                           DOCTOR_NAME_ANNOUNCEMENT_ORGANIZATION,
                           DOCTOR_NAME_ANNOUNCEMENT_PLATFORM)
from common.models import Branch, Organization

ORG = "dna-q-org"
BRANCH = "dna-q-branch"
DOCTOR = "dna-q-doc"
DOCTOR_NAME = "Dr. Kamal Hossain"
RECP = "dna_q_recp"
PATIENT = "dna-q-patient"


@pytest.fixture(scope="module")
def client():
    return TestClient(load_app("queuing"))


@pytest.fixture(autouse=True)
def _world(client):
    ensure_org(ORG)
    ensure_branch(BRANCH, ORG)
    ensure_doctor(DOCTOR, ORG, name=DOCTOR_NAME)
    ensure_patient(PATIENT, ORG)
    ensure_user(RECP, "receptionist", ORG, BRANCH)
    _configure()
    yield
    _configure()


def _configure(org_block=None, branch_block=None):
    """Write the two policy blocks directly — the API has its own tests."""
    with db_session() as s:
        org = s.query(Organization).filter(Organization.id == ORG).first()
        branch = s.query(Branch).filter(Branch.id == BRANCH).first()
        org.config = ({DOCTOR_NAME_ANNOUNCEMENT_CONFIG_KEY: org_block}
                      if org_block else {})
        branch.config = ({DOCTOR_NAME_ANNOUNCEMENT_CONFIG_KEY: branch_block}
                         if branch_block else {})
        s.commit()


def _enqueue(client, **extra):
    """A fresh patient per entry, so the duplicate-in-queue rule never fires."""
    patient = ensure_patient(uniq("dna-q-patient"), ORG)
    body = {"doctor_id": DOCTOR, "patient_id": patient,
            "entry_source": "walk_in"}
    body.update(extra)
    return client.post("/api/v1/queue/enqueue", headers=headers(RECP),
                       json=body)


def _entry(client, **extra):
    r = _enqueue(client, **extra)
    assert r.status_code == 201, r.text
    return r.json()


class TestPublishedPolicy:
    def test_an_upgraded_installation_stays_silent(self, client):
        """The safe default, and the field that says why (requirement 7)."""
        entry = _entry(client)
        assert entry["include_doctor_name"] is False
        assert entry["doctor_name_policy_source"] == "default"
        assert entry["doctor_name"] == DOCTOR_NAME, (
            "the name is available; the policy is what withholds it")

    def test_the_organization_value_is_published(self, client):
        _configure({DOCTOR_NAME_ANNOUNCEMENT_ORGANIZATION: True})
        entry = _entry(client)
        assert entry["include_doctor_name"] is True
        assert entry["doctor_name_policy_source"] == "organization"

    def test_the_platform_policy_is_published(self, client):
        _configure({DOCTOR_NAME_ANNOUNCEMENT_PLATFORM: True})
        entry = _entry(client)
        assert entry["include_doctor_name"] is True
        assert entry["doctor_name_policy_source"] == "platform"

    def test_the_organization_value_wins_over_the_platform_policy(self, client):
        _configure({DOCTOR_NAME_ANNOUNCEMENT_ORGANIZATION: False,
                    DOCTOR_NAME_ANNOUNCEMENT_PLATFORM: True})
        entry = _entry(client)
        assert entry["include_doctor_name"] is False
        assert entry["doctor_name_policy_source"] == "organization"

    def test_a_branch_override_wins_over_the_organization(self, client):
        _configure({DOCTOR_NAME_ANNOUNCEMENT_ORGANIZATION: True},
                   {"include_doctor_name": False})
        entry = _entry(client)
        assert entry["include_doctor_name"] is False
        assert entry["doctor_name_policy_source"] == "branch"

    def test_a_branch_override_enables_it_against_a_silent_organization(
            self, client):
        _configure(None, {"include_doctor_name": True})
        entry = _entry(client)
        assert entry["include_doctor_name"] is True
        assert entry["doctor_name_policy_source"] == "branch"

    def test_an_inherited_branch_follows_the_organization(self, client):
        _configure({DOCTOR_NAME_ANNOUNCEMENT_ORGANIZATION: True},
                   {"updated_by": "someone"})
        entry = _entry(client)
        assert entry["include_doctor_name"] is True
        assert entry["doctor_name_policy_source"] == "organization"

    def test_a_malformed_stored_value_is_not_published_as_enabled(self, client):
        _configure({DOCTOR_NAME_ANNOUNCEMENT_ORGANIZATION: "true"})
        entry = _entry(client)
        assert entry["include_doctor_name"] is False
        assert entry["doctor_name_policy_source"] == "default"

    def test_a_client_cannot_switch_a_name_on_by_asking(self, client):
        r = _enqueue(client, include_doctor_name=True,
                     doctor_name_policy_source="branch")
        assert r.status_code in (201, 422), r.text
        if r.status_code == 201:
            assert r.json()["include_doctor_name"] is False
            assert r.json()["doctor_name_policy_source"] == "default"

    def test_the_queue_list_carries_the_fields_on_every_entry(self, client):
        _configure({DOCTOR_NAME_ANNOUNCEMENT_ORGANIZATION: True})
        first = _entry(client)
        _entry(client)
        r = client.get("/api/v1/queue", headers=headers(RECP),
                       params={"doctor_id": DOCTOR, "date": first["date"]})
        assert r.status_code == 200, r.text
        entries = r.json()["entries"]
        assert len(entries) >= 2
        for entry in entries:
            assert entry["include_doctor_name"] is True
            assert entry["doctor_name_policy_source"] == "organization"

    def test_a_call_response_carries_the_fields(self, client):
        _configure({DOCTOR_NAME_ANNOUNCEMENT_ORGANIZATION: True})
        entry = _entry(client)
        r = client.patch(f"/api/v1/queue/{entry['id']}", headers=headers(RECP),
                         json={"action": "call"})
        assert r.status_code == 200, r.text
        called = r.json()
        assert called["include_doctor_name"] is True
        assert called["doctor_name_policy_source"] == "organization"

