"""W4.4 — the CSV export over HTTP: authorization, scope, filters, fidelity.

The rules this module exists to prove, and why each needs a database:

* **the export is authorized by the server, not by a hidden button.**  The route
  carries the same ``require_permission("appointment.read")`` dependency as the
  screen, so a caller without the capability gets 403 whatever the browser shows,
  and a foreign branch gets the non-disclosing 404 the scope rules require;
* **the scope is the token's, not the request's.**  A receptionist exporting
  without ``branch_id`` gets their own branch and never another branch's rows,
  even though the query string can name one;
* **the file equals the screen.**  Both endpoints are called with the same
  filters and the exported figures are compared with the JSON figures, row for
  row — the export cannot drift from the report it claims to be;
* **filters behave identically on both.**  An invalid date, an impossible range
  or a foreign doctor is refused with the same status by both routes.

**BLOCKED on this host (blocker B-5).**  PostgreSQL is not reachable, so these
tests have not run.  They are recorded as BLOCKED in the W4.4 report and must not
be reported as passing.  The DB-free half of the same requirements —
formula injection, escaping, Unicode, empty results, larger payloads, the shared
computation and the route's capability, read from the source — is asserted in
``tests/test_report_export.py``, which does run here (44 tests, green).
"""

import csv
import io
import os
import sys
from datetime import date, datetime, timezone

import pytest
from fastapi.testclient import TestClient

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from tests.amsdp_test_support import (        # noqa: E402
    db_session, ensure_branch, ensure_doctor, ensure_org, ensure_patient,
    ensure_user, headers, load_app, purge_org)

from common.models import Appointment, QueueEntry  # noqa: E402

DAY = date(2026, 3, 10)
DAY_TEXT = DAY.isoformat()

ORG = "w44-org"
OTHER_ORG = "w44-other-org"
BRANCH_A = "w44-branch-a"
BRANCH_B = "w44-branch-b"
DOCTOR = "w44-doctor"
OTHER_DOCTOR = "w44-doctor-b"
PATIENT = "w44-patient"
# Rows that belong to the *other* organization.  A foreign-organization test
# needs a foreign appointment that is otherwise well formed.
OTHER_BRANCH = "w44-other-branch"
OTHER_ORG_DOCTOR = "w44-other-doctor"
OTHER_PATIENT = "w44-other-patient"

SCREEN = "/api/v1/reports/operational"
EXPORT = "/api/v1/reports/operational.csv"


@pytest.fixture(scope="module")
def client():
    ensure_org(ORG)
    ensure_org(OTHER_ORG)
    ensure_branch(BRANCH_A, ORG)
    ensure_branch(BRANCH_B, ORG)
    ensure_doctor(DOCTOR, ORG, name="Dr. Export", mobile="01700000401")
    ensure_doctor(OTHER_DOCTOR, ORG, name="Dr. Export B", mobile="01700000402")
    ensure_patient(PATIENT, ORG, name="Export Patient", mobile="01700000403")
    ensure_branch(OTHER_BRANCH, OTHER_ORG)
    ensure_doctor(OTHER_ORG_DOCTOR, OTHER_ORG, name="Dr. Export Other",
                  mobile="01700000404")
    ensure_patient(OTHER_PATIENT, OTHER_ORG, name="Other Patient",
                   mobile="01700000405")
    ensure_user("w44_admin", "org_admin", ORG)
    ensure_user("w44_desk_a", "receptionist", ORG, BRANCH_A)
    # Holds platform capabilities only: authenticated, and deliberately without
    # ``appointment.read`` — the case where a hidden button would be the only
    # thing standing between a caller and the export.
    ensure_user("w44_platform", "platform_admin", ORG)
    return TestClient(load_app("appointment"))


@pytest.fixture(autouse=True)
def clean():
    purge_org(ORG)
    purge_org(OTHER_ORG)
    # A patient is a business row and ``purge_org`` removes it; the reference
    # rows the purge keeps (org, branch, doctor, staff) are what the fixtures
    # above seeded once per module.
    ensure_patient(PATIENT, ORG, name="Export Patient", mobile="01700000403")
    ensure_patient(OTHER_PATIENT, OTHER_ORG, name="Other Patient",
                   mobile="01700000405")
    yield


def _appointment(appt_id, *, status="BOOKED", source="reception",
                 branch=BRANCH_A, day=DAY, org=ORG, doctor=DOCTOR,
                 patient=PATIENT):
    with db_session() as s:
        s.add(Appointment(id=appt_id, organization_id=org, branch_id=branch,
                          patient_id=patient, doctor_id=doctor,
                          appointment_date=day, status=status,
                          booking_source=source, appointment_type="scheduled"))
        s.commit()


def _queue_entry(entry_id, *, position=1, status="waiting",
                 history=None, source="appointment", branch=BRANCH_A, day=DAY):
    created = datetime(2026, 3, 10, 9, 0, tzinfo=timezone.utc)
    with db_session() as s:
        s.add(QueueEntry(id=entry_id, organization_id=ORG, branch_id=branch,
                         doctor_id=DOCTOR, date=day, position=position,
                         token=f"T{position}", patient_id=PATIENT, status=status,
                         entry_source=source,
                         status_history=history or [{"status": status}],
                         created_at=created))
        s.commit()


def _get(client, path, who="w44_admin", **params):
    query = "&".join("%s=%s" % (k, v) for k, v in params.items() if v is not None)
    return client.get(path + ("?" + query if query else ""), headers=headers(who))


def _screen(client, **params):
    response = _get(client, SCREEN, **params)
    assert response.status_code == 200, response.text
    return response.json()


def _export(client, **params):
    response = _get(client, EXPORT, **params)
    assert response.status_code == 200, response.text
    return response


def _rows(text):
    """``[(section, metric, key, value)]`` from an exported document."""
    body = text.lstrip("\ufeff")
    return [tuple(row) for row in csv.reader(io.StringIO(body))][1:]


def _figure(text, section, metric, key=""):
    for row in _rows(text):
        if row[0] == section and row[1] == metric and row[2] == key:
            return row[3]
    raise AssertionError("no row %s/%s/%s" % (section, metric, key))


# ---------------------------------------------------------------------------
# The download itself
# ---------------------------------------------------------------------------

def test_the_export_is_a_utf8_csv_attachment_with_a_dated_name(client):
    _appointment("w44-a1")
    response = _export(client, date=DAY_TEXT)
    assert response.headers["content-type"].startswith("text/csv")
    assert "charset=utf-8" in response.headers["content-type"]
    disposition = response.headers["content-disposition"]
    assert disposition.startswith("attachment;")
    assert DAY_TEXT in disposition
    assert response.headers["cache-control"] == "no-store"
    assert response.headers["x-content-type-options"] == "nosniff"
    assert response.content.startswith(b"\xef\xbb\xbf")
    assert b"section,metric,key,value" in response.content


def test_a_range_puts_both_days_in_the_filename(client):
    response = _export(client, from_date=DAY_TEXT, to_date=DAY_TEXT)
    assert response.status_code == 200
    assert "2026-03-10" in response.headers["content-disposition"]


# ---------------------------------------------------------------------------
# Authorization — server side, not a hidden button
# ---------------------------------------------------------------------------

def test_a_caller_without_appointment_read_is_refused(client):
    """A platform role holds platform.* capabilities, not tenant report access."""
    assert _get(client, SCREEN, who="w44_platform", date=DAY_TEXT).status_code == 403
    assert _get(client, EXPORT, who="w44_platform", date=DAY_TEXT).status_code == 403


def test_the_export_needs_a_token(client):
    assert client.get(EXPORT + "?date=" + DAY_TEXT).status_code in (401, 403)


def test_a_foreign_branch_is_a_non_disclosing_404_on_both_routes(client):
    response = _get(client, EXPORT, who="w44_desk_a", branch_id=BRANCH_B)
    assert response.status_code == 404, response.text
    assert _get(client, SCREEN, who="w44_desk_a", branch_id=BRANCH_B).status_code == 404


# ---------------------------------------------------------------------------
# Scope — the token decides, the query string does not
# ---------------------------------------------------------------------------

def test_a_receptionist_exports_only_their_own_branch(client):
    _appointment("w44-a1", branch=BRANCH_A)
    _appointment("w44-b1", branch=BRANCH_B)
    text = _export(client, who="w44_desk_a", date=DAY_TEXT).text
    assert _figure(text, "appointments", "total") == "1"
    assert _figure(text, "report", "branch_id") == BRANCH_A
    keys = [row[2] for row in _rows(text) if row[0] == "appointments_by_branch"]
    assert keys == [BRANCH_A]


def test_an_administrator_sees_the_whole_organisation(client):
    _appointment("w44-a1", branch=BRANCH_A)
    _appointment("w44-b1", branch=BRANCH_B)
    text = _export(client, date=DAY_TEXT).text
    assert _figure(text, "appointments", "total") == "2"
    assert sorted(row[2] for row in _rows(text)
                  if row[0] == "appointments_by_branch") == [BRANCH_A, BRANCH_B]


def test_another_organisations_rows_never_enter_the_export(client):
    # Foreign by *organization*, not by a malformed row: an appointment whose
    # patient and branch belong to another organization is not a valid business
    # row at all, and pointing one at this organization's patient left it behind
    # for the next purge to trip over (run 65: thirteen teardown errors on
    # ``appointments_patient_id_fkey``).
    _appointment("w44-a1")
    _appointment("w44-x1", org=OTHER_ORG, branch=OTHER_BRANCH,
                 patient=OTHER_PATIENT, doctor=OTHER_ORG_DOCTOR)
    assert _figure(_export(client, date=DAY_TEXT).text,
                   "appointments", "total") == "1"


# ---------------------------------------------------------------------------
# Fidelity — the file is the screen
# ---------------------------------------------------------------------------

def test_the_exported_figures_equal_the_screens_figures(client):
    _appointment("w44-a1", status="BOOKED")
    _appointment("w44-a2", status="COMPLETED", source="walk_in")
    _appointment("w44-a3", status="CANCELLED", source="online", branch=BRANCH_B)
    _queue_entry("w44-q1", status="waiting")
    _queue_entry("w44-q2", position=2, status="completed",
                 history=[{"status": "waiting"}, {"status": "completed"}])

    screen = _screen(client, date=DAY_TEXT)
    text = _export(client, date=DAY_TEXT).text

    assert _figure(text, "appointments", "total") == str(
        screen["appointments"]["total"]) == "3"
    for name, count in screen["br43"].items():
        assert _figure(text, "headline", name) == str(count), name
    for status, count in screen["status_counts"].items():
        assert _figure(text, "status", "count", status) == str(count), status
    assert _figure(text, "walk_ins", "count") == str(screen["walk_ins"])
    for row in screen["booking_sources"]:
        assert _figure(text, "booking_source", "count",
                       row["source"]) == str(row["count"])
    assert _figure(text, "queue", "entries") == str(
        screen["queue_activity"]["entries"])
    for state, count in screen["queue_activity"]["by_status"].items():
        assert _figure(text, "queue_status", "count", state) == str(count)
    assert _figure(text, "utilisation", "capacity") == str(
        screen["utilisation"]["capacity"])
    for row in screen["utilisation"]["by_doctor"]:
        assert _figure(text, "utilisation_by_doctor", "percent",
                       row["doctor_id"]) == str(row["percent"])
    for name, value in screen["reconciliation"].items():
        assert _figure(text, "reconciliation", name) == str(value), name
    assert _figure(text, "report", "from") == screen["from"]
    assert _figure(text, "report", "to") == screen["to"]


def test_the_exported_day_counts_still_reconcile(client):
    for i in range(5):
        _appointment("w44-r%d" % i, status="BOOKED" if i % 2 else "COMPLETED")
    text = _export(client, date=DAY_TEXT).text
    counted = sum(int(row[3]) for row in _rows(text)
                  if row[0] == "appointments_by_day")
    assert counted == int(_figure(text, "appointments", "total")) == 5


def test_the_doctor_filter_keeps_both_reports_in_step(client):
    _appointment("w44-a1", doctor=DOCTOR)
    _appointment("w44-a2", doctor=OTHER_DOCTOR)
    screen = _screen(client, date=DAY_TEXT, doctor_id=DOCTOR)
    text = _export(client, date=DAY_TEXT, doctor_id=DOCTOR).text
    assert screen["appointments"]["total"] == 1
    assert _figure(text, "appointments", "total") == "1"
    assert _figure(text, "report", "doctor_id") == DOCTOR


# ---------------------------------------------------------------------------
# Filters — refused identically by both routes
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("params", [
    {"date": "2026-13-01"},
    {"date": DAY_TEXT, "from_date": DAY_TEXT},
    {"from_date": DAY_TEXT},
    {"from_date": "2026-03-10", "to_date": "2026-03-01"},
    {"from_date": "2025-01-01", "to_date": "2026-03-10"},
    {"doctor_id": "w44-no-such-doctor"},
])
def test_both_routes_refuse_the_same_bad_filters(client, params):
    screen = _get(client, SCREEN, **params)
    export = _get(client, EXPORT, **params)
    assert screen.status_code == export.status_code, (screen.text, export.text)
    assert 400 <= export.status_code < 500, export.status_code


# ---------------------------------------------------------------------------
# Unicode and formula injection, over HTTP rather than in isolation
# ---------------------------------------------------------------------------

def test_a_bangla_booking_source_survives_the_download(client):
    _appointment("w44-a1", source="রিসেপশন")
    response = _export(client, date=DAY_TEXT)
    assert "রিসেপশন".encode("utf-8") in response.content
    assert _figure(response.text, "booking_source", "count", "রিসেপশন") == "1"


def test_a_formula_shaped_value_is_inert_in_the_download(client):
    _appointment("w44-a1", source="=1+1")
    text = _export(client, date=DAY_TEXT).text
    keys = [row[2] for row in _rows(text) if row[0] == "booking_source"]
    assert keys == ["'=1+1"]
    for row in _rows(text):
        for cell in row:
            assert cell.lstrip(" ")[:1] not in ("=", "+", "-", "@", "\t", "\r"), cell


def test_an_empty_day_downloads_a_valid_empty_report(client):
    text = _export(client, date=DAY_TEXT).text
    assert _figure(text, "appointments", "total") == "0"
    assert _figure(text, "headline", "booked") == "0"
    assert [row for row in _rows(text) if row[0] == "appointments_by_doctor"] == []


def test_a_larger_day_exports_every_row_once(client):
    for i in range(40):
        _appointment("w44-m%02d" % i, doctor=DOCTOR if i % 2 else OTHER_DOCTOR)
    text = _export(client, date=DAY_TEXT).text
    assert _figure(text, "appointments", "total") == "40"
    counts = {row[2]: int(row[3]) for row in _rows(text)
              if row[0] == "appointments_by_doctor"}
    assert counts == {DOCTOR: 20, OTHER_DOCTOR: 20}
    # Nothing in a large file breaks the four-column shape.
    assert [row for row in _rows(text) if len(row) != 4] == []
