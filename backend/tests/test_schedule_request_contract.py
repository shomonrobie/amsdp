"""DR-WORK-04 — the rules of a schedule-change request, without a database.

What is proved here, and what is not
------------------------------------
These are **contract** tests.  They exercise the decisions the workflow makes —
which types and statuses exist, which request shapes are refused and with which
code, which state a decision is legal from, when two requests conflict, what an
approval would touch, what the created block says, and whether the enforcement
window is in the future — by calling the modules directly, with no session and no
server process.

They deliberately do **not** claim the API works.  Persistence, the audit rows,
the 403/404 answers, the impact acknowledgement, the multi-branch scope and the
"no appointment was touched" property are exercised by
``test_schedule_change_requests.py``, which needs PostgreSQL.  That module is
**written and not run** on this workstation (``.clinerules`` §13.5: no
disposable database is reachable here and ``amsdp`` must not be purged), and the
implementation report says so in the same words.  A green run here means *the
rules are right*, not *the feature is verified*.

The source-level guards at the end are the part that catches the regression a
green unit test cannot see: a new write route that forgets to audit, an approval
that forgets the impact gate, or a service that starts mutating appointments.
"""

import ast
import os
import re
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from common.models import ScheduleChangeRequest                  # noqa: E402
from common.permissions import (DELEGABLE_CAPABILITIES,          # noqa: E402
                                check as permission_check)
from common.schedule_requests import (                           # noqa: E402
    APPROVED, ERRORS, MAX_REASON_LENGTH, MAX_REQUEST_DAYS, OCCUPYING_STATUSES,
    PENDING, REJECTED, REQUEST_TYPES, STATUSES, WITHDRAWN, block_reason,
    enforceable, impact_summary, is_duplicate, label_window, parse_date,
    type_label, validate_decision, validate_request, window_kind,
    windows_overlap,
)

BACKEND = Path(__file__).resolve().parents[1]
SERVICE = BACKEND / "scheduling" / "requests.py"
SCHEDULING_MAIN = BACKEND / "scheduling" / "main.py"
APPOINTMENT_MAIN = BACKEND / "appointment" / "main.py"
COMMON_AVAILABILITY = BACKEND / "common" / "availability.py"
MODEL = BACKEND / "common" / "models.py"
MIGRATION = (BACKEND / "alembic" / "versions"
             / "d1a4c7e92b38_add_schedule_change_requests.py")


def request(**overrides):
    """The minimum valid request, with the named fields replaced."""
    payload = {
        "request_type": "planned_leave",
        "start_date": "2026-12-10",
        "end_date": "2026-12-12",
        "start_time": None,
        "end_time": None,
        "reason": "family wedding",
    }
    payload.update(overrides)
    return validate_request(**payload)


def error_of(**overrides):
    built = request(**overrides)
    assert built["ok"] is False, overrides
    return built["error"]


def tuple_after(source: str, name: str):
    """The quoted upper-case values of ``name = ( … )`` in *source*."""
    start = source.index(name + " = (")
    end = source.index(")", start)
    return tuple(re.findall(r'"([A-Z_]+)"', source[start:end]))


# ---------------------------------------------------------------------------
# Vocabulary, and drift between the modules that share it
# ---------------------------------------------------------------------------

def test_the_four_request_types_are_the_four_the_work_order_names():
    assert REQUEST_TYPES == ("planned_leave", "sick_leave", "adjusted_hours",
                             "schedule_change")
    # The label is derived, never a second table to keep in step.
    assert type_label("planned_leave") == "planned leave"
    assert type_label("") == "request"


def test_the_lifecycle_has_one_live_state_and_three_terminal_records():
    assert STATUSES == (PENDING, APPROVED, REJECTED, WITHDRAWN)
    assert len(set(STATUSES)) == 4
    # No status is a delete: every one of them is a stored answer.
    assert "deleted" not in STATUSES and "cancelled" not in STATUSES


def test_the_occupying_statuses_match_both_services_that_define_them():
    """One definition of "this booking still occupies a slot" (BR §23.7)."""
    assert OCCUPYING_STATUSES == ("BOOKED", "AWAITING_CONFIRMATION",
                                  "CONFIRMED", "CHECKED_IN", "IN_QUEUE")
    for path, name in ((COMMON_AVAILABILITY, "ACTIVE_BOOKING_STATUSES"),
                       (APPOINTMENT_MAIN, "APPOINTMENT_ACTIVE_STATUSES")):
        assert tuple_after(path.read_text(encoding="utf-8"), name) \
            == OCCUPYING_STATUSES, path.name
    # VS-09 moved the availability calculation to common/availability.py; the
    # scheduling route must re-export that one definition, never re-declare it.
    scheduling_source = SCHEDULING_MAIN.read_text(encoding="utf-8")
    assert "from common.availability import ACTIVE_BOOKING_STATUSES" in scheduling_source
    assert "ACTIVE_BOOKING_STATUSES = (" not in scheduling_source


# ---------------------------------------------------------------------------
# Filing: what is accepted and what is refused, with which code
# ---------------------------------------------------------------------------

def test_a_valid_request_is_normalised_exactly_as_it_is_stored():
    built = request()
    assert built["ok"] is True
    assert built["value"] == {
        "request_type": "planned_leave",
        "start_date": date(2026, 12, 10),
        "end_date": date(2026, 12, 12),
        "start_time": None,
        "end_time": None,
        "reason": "family wedding",
    }


def test_an_omitted_end_date_is_the_start_date_and_values_are_trimmed():
    one_day = request(end_date=None)
    assert one_day["ok"] is True
    assert one_day["value"]["end_date"] == date(2026, 12, 10)

    windowed = request(start_time=" 09:00 ", end_time="11:00",
                       reason="  theatre list  ")
    assert windowed["ok"] is True
    assert windowed["value"]["start_time"] == "09:00"
    assert windowed["value"]["reason"] == "theatre list"


def test_an_unknown_type_is_refused_rather_than_stored():
    assert error_of(request_type="holiday") == "request_type_unknown"
    assert error_of(request_type="") == "request_type_unknown"
    assert error_of(request_type="Planned_Leave") == "request_type_unknown"


def test_dates_must_exist_must_not_invert_and_may_not_exceed_a_year():
    assert error_of(start_date="") == "start_date_required"
    assert error_of(start_date="2026-2-1") == "date_format"
    assert error_of(start_date="2026-02-30") == "date_format"
    assert error_of(end_date="2026-12-09") == "end_before_start"
    assert MAX_REQUEST_DAYS == 366
    assert request(start_date="2026-01-01", end_date="2026-12-31")["ok"] is True
    assert error_of(start_date="2026-01-01",
                    end_date="2027-01-02") == "too_long"


def test_a_half_window_is_refused_and_a_backwards_window_has_its_own_code():
    assert error_of(start_time="09:00") == "half_window"
    assert error_of(end_time="11:00") == "half_window"
    assert error_of(start_time="9:00", end_time="11:00") == "time_format"
    assert error_of(start_time="11:00", end_time="11:00") == "window_order"
    assert error_of(start_time="12:00", end_time="11:00") == "window_order"


def test_the_reason_is_mandatory_and_bounded_like_a_block_reason():
    assert error_of(reason="") == "reason_required"
    assert error_of(reason="   ") == "reason_required"
    assert error_of(reason="ab") == "reason_short"
    assert request(reason="abc")["ok"] is True
    assert request(reason="x" * MAX_REASON_LENGTH)["ok"] is True
    assert error_of(reason="x" * (MAX_REASON_LENGTH + 1)) == "reason_long"


def test_every_error_code_carries_a_sentence_the_audit_can_quote():
    for code, text in ERRORS.items():
        assert text and text == text.strip(), code
    assert ERRORS["impact_mismatch"]


# ---------------------------------------------------------------------------
# Deciding: one live state, and a rejection that must say why
# ---------------------------------------------------------------------------

def test_only_a_pending_request_can_be_decided():
    for action in ("approve", "reject", "withdraw"):
        # A rejection carries its reason (asserted below); the state is what this
        # test is about, so a reason is supplied for every action.
        assert validate_decision(action=action, status=PENDING,
                                 reason="clinic closed")["ok"] is True
        for terminal in (APPROVED, REJECTED, WITHDRAWN):
            assert validate_decision(action=action, status=terminal)["error"] \
                == "not_pending", (action, terminal)
    # An unknown action is refused rather than treated as an approval.
    assert validate_decision(action="cancel", status=PENDING)["error"] \
        == "not_pending"


def test_a_rejection_states_its_reason_and_an_approval_may_be_silent():
    assert validate_decision(action="reject", status=PENDING)["error"] \
        == "decision_reason_required"
    assert validate_decision(action="reject", status=PENDING,
                             reason="clinic is short-staffed that week")["ok"]
    approved = validate_decision(action="approve", status=PENDING)
    assert approved["ok"] is True and approved["value"]["reason"] == ""
    # When a reason is given it is bounded like every other stored reason.
    assert validate_decision(action="reject", status=PENDING,
                             reason="ab", require_reason=True)["error"] \
        == "reason_short"


# ---------------------------------------------------------------------------
# Conflicts: duplicate and overlapping pending requests
# ---------------------------------------------------------------------------

def span(start, end=None, start_time=None, end_time=None,
         request_type="planned_leave"):
    return {"request_type": request_type, "start_date": start,
            "end_date": end or start, "start_time": start_time,
            "end_time": end_time}


def test_a_whole_day_span_overlaps_every_span_on_its_dates():
    whole = span("2026-12-10", "2026-12-12")
    assert windows_overlap(span("2026-12-12"), whole) is True
    assert windows_overlap(span("2026-11-30", "2026-12-10"), whole) is True
    assert windows_overlap(span("2026-12-13"), whole) is False
    assert windows_overlap(span("2026-12-01", "2026-12-09"), whole) is False


def test_two_windows_overlap_only_when_the_hours_intersect():
    existing = span("2026-12-10", start_time="09:00", end_time="10:00")
    def at(start, end):
        return windows_overlap(
            span("2026-12-10", start_time=start, end_time=end), existing)
    assert at("09:30", "09:45") is True     # inside
    assert at("08:00", "09:30") is True     # overlaps the start
    assert at("09:30", "11:00") is True     # overlaps the end
    assert at("10:00", "11:00") is False    # touches — the block rule's answer
    assert at("08:00", "09:00") is False    # touches
    assert at("07:00", "08:00") is False    # before


def test_a_window_inside_a_whole_day_span_conflicts_and_a_date_object_works():
    assert windows_overlap(span("2026-12-10", start_time="09:00",
                                end_time="10:00"),
                           span("2026-12-10", "2026-12-11")) is True
    # The rows the service reads carry ``datetime.date``, not strings.
    assert windows_overlap({"start_date": date(2026, 12, 11),
                            "end_date": date(2026, 12, 11)},
                           span("2026-12-10", "2026-12-12")) is True


def test_an_unreadable_span_never_reports_a_conflict():
    # Degrade to "no conflict": a malformed stored row must not refuse every
    # request the doctor files afterwards (the F-14 rule, applied here).
    assert windows_overlap({"start_date": "", "end_date": ""},
                           span("2026-12-10")) is False
    assert windows_overlap(span("2026-12-10"), {}) is False


def test_a_duplicate_is_the_same_type_on_the_same_dates_with_the_same_window():
    first = span("2026-12-10", "2026-12-12")
    assert is_duplicate(first, span("2026-12-10", "2026-12-12")) is True
    # A different type over the same dates is a *conflict*, not a duplicate:
    # sick leave after planned leave is a real second question.
    assert is_duplicate(first, span("2026-12-10", "2026-12-12",
                                    request_type="sick_leave")) is False
    assert is_duplicate(first, span("2026-12-10", "2026-12-13")) is False
    windowed = span("2026-12-10", start_time="09:00", end_time="10:00")
    assert is_duplicate(windowed, span("2026-12-10", start_time="09:00",
                                       end_time="10:00")) is True
    assert is_duplicate(windowed, first) is False


# ---------------------------------------------------------------------------
# Impact and the created block
# ---------------------------------------------------------------------------

def appointment(appointment_id, day, status="BOOKED"):
    return {"id": appointment_id, "date": day, "status": status,
            "patient_name": "must not be copied"}


def test_the_impact_summary_counts_days_and_statuses_without_identities():
    summary = impact_summary([
        appointment("a1", "2026-12-10"),
        appointment("a2", "2026-12-10", "CONFIRMED"),
        appointment("a3", "2026-12-11"),
    ])
    assert summary["count"] == 3
    assert summary["by_status"] == {"BOOKED": 2, "CONFIRMED": 1}
    assert summary["days"] == 2
    assert summary["first_date"] == "2026-12-10"
    assert summary["last_date"] == "2026-12-11"
    assert summary["appointment_ids"] == ["a1", "a2", "a3"]
    # Data minimisation (BR §41): the stored summary carries ids, never names.
    assert "patient_name" not in summary
    assert "must not be copied" not in str(summary)


def test_an_empty_or_junk_impact_is_a_zero_and_never_a_crash():
    assert impact_summary(None)["count"] == 0
    assert impact_summary([])["days"] == 0
    assert impact_summary(["nonsense", None])["count"] == 0
    summary = impact_summary([appointment("a1", "2026-12-10",
                                          status="")])
    assert summary["by_status"] == {"UNKNOWN": 1}


def test_the_listed_ids_are_capped_so_a_year_of_leave_cannot_flood_a_browser():
    rows = [appointment(f"a{index}", "2026-12-10") for index in range(120)]
    summary = impact_summary(rows)
    assert summary["count"] == 120          # the count is always complete
    assert len(summary["appointment_ids"]) == 50
    assert summary["truncated"] is True
    assert impact_summary(rows[:3])["truncated"] is False


def test_the_block_created_by_an_approval_names_the_kind_of_absence():
    assert block_reason("planned_leave", "family wedding") \
        == "planned leave: family wedding"
    assert block_reason("sick_leave", "") == "sick leave"
    # The block column holds 200 characters, so the joined text is trimmed here
    # rather than raising a database error at approval time.
    long = block_reason("adjusted_hours", "x" * 200)
    assert len(long) == MAX_REASON_LENGTH
    assert long.startswith("adjusted hours: ")


def test_the_window_label_is_the_block_module_s_own_wording():
    assert label_window(None, None) == "all day"
    assert label_window("09:00", "11:00") == "09:00–11:00"
    assert window_kind(None, None) == "whole_day"
    assert window_kind("09:00", "11:00") == "window"
    assert window_kind("11:00", "09:00") == "malformed"


# ---------------------------------------------------------------------------
# Enforceability — BR §13.7: a change applies prospectively
# ---------------------------------------------------------------------------

def test_a_future_window_is_enforceable_and_starts_where_it_starts():
    answer = enforceable("2026-12-10", "2026-12-12", today=date(2026, 12, 4))
    assert answer == {"enforceable": True, "from": "2026-12-10",
                      "past_only": False}


def test_a_window_that_has_already_begun_is_enforceable_from_today():
    answer = enforceable("2026-12-01", "2026-12-12", today=date(2026, 12, 4))
    assert answer["enforceable"] is True
    assert answer["from"] == "2026-12-04"


def test_a_window_entirely_in_the_past_is_recorded_but_blocks_nothing():
    answer = enforceable("2026-11-01", "2026-11-03", today=date(2026, 12, 4))
    assert answer == {"enforceable": False, "from": "", "past_only": True}


def test_an_unreadable_window_is_never_reported_as_enforceable():
    assert enforceable("nonsense", "2026-12-12")["enforceable"] is False
    assert parse_date("2026-02-30") is None
    assert parse_date("2026-12-4") is None        # not zero-padded
    # A real ``date`` round-trips, because ``str()`` produces ISO for it.
    assert parse_date(date(2026, 12, 4)) == date(2026, 12, 4)


# ---------------------------------------------------------------------------
# Permissions — asking and granting are different capabilities
# ---------------------------------------------------------------------------

def test_a_doctor_may_ask_and_may_not_grant():
    assert permission_check("schedule.request", "doctor") is True
    assert permission_check("schedule.approve", "doctor") is False
    # The doctor still cannot write a schedule or a block directly.
    assert permission_check("schedule.manage", "doctor") is False


def test_only_the_administrative_roles_review():
    for role in ("super_admin", "org_admin", "branch_admin"):
        assert permission_check("schedule.approve", role) is True, role
        # Through the ``schedule.*`` namespace — no new capability is invented
        # for the administrators; the namespace already covered the name.
        assert permission_check("schedule.request", role) is True, role
    for role in ("receptionist", "assistant"):
        assert permission_check("schedule.request", role) is False, role
        assert permission_check("schedule.approve", role) is False, role


def test_neither_new_capability_is_delegable_by_grant():
    """A grant may widen an existing authority; it may not create this one."""
    assert "schedule.request" not in DELEGABLE_CAPABILITIES
    assert "schedule.approve" not in DELEGABLE_CAPABILITIES


# ---------------------------------------------------------------------------
# The table's own guarantees
# ---------------------------------------------------------------------------

def test_the_table_carries_the_constraints_the_rules_depend_on():
    table = ScheduleChangeRequest.__table__
    assert table.name == "schedule_change_requests"
    names = {constraint.name for constraint in table.constraints
             if constraint.name}
    assert {"ck_request_dates_ordered", "ck_request_window_pair"} <= names
    indexes = {index.name: index for index in table.indexes}
    duplicate = indexes["uq_request_pending_duplicate"]
    assert duplicate.unique is True
    # Partial, so a decided row may repeat history.
    assert "pending" in str(duplicate.dialect_options["postgresql"]["where"])
    # The tenant key is one column and it is required.
    assert table.columns["organization_id"].nullable is False
    assert table.columns["requested_by"].nullable is False
    assert table.columns["status"].nullable is False
    # Nothing is nullable that the workflow cannot answer without.
    for column in ("schedule_id", "doctor_id", "request_type", "start_date",
                   "end_date", "reason"):
        assert table.columns[column].nullable is False, column


# ---------------------------------------------------------------------------
# Source guards — the regressions a unit test cannot see
# ---------------------------------------------------------------------------

def called_names(node) -> set:
    """Every function name called inside *node*, bare or dotted."""
    names = set()
    for child in ast.walk(node):
        if isinstance(child, ast.Call):
            if isinstance(child.func, ast.Name):
                names.add(child.func.id)
            elif isinstance(child.func, ast.Attribute):
                names.add(child.func.attr)
    return names


def routes(path):
    """``[(verb, function_node)]`` for every ``@router.<verb>`` route."""
    tree = ast.parse(path.read_text(encoding="utf-8"))
    found = []
    for node in tree.body:
        if not isinstance(node, ast.FunctionDef):
            continue
        for decorator in node.decorator_list:
            if (isinstance(decorator, ast.Call)
                    and isinstance(decorator.func, ast.Attribute)
                    and isinstance(decorator.func.value, ast.Name)
                    and decorator.func.value.id == "router"):
                found.append((decorator.func.attr, node))
    return found


def down_revisions(text: str):
    """Every revision id in a migration's ``down_revision`` (it may be a merge).

    ``rindex`` on purpose: several migrations *mention* ``down_revision`` in
    their docstring, and only the last occurrence is the assignment Alembic
    reads.
    """
    start = text.rindex("down_revision: Union")
    end = text.index("branch_labels", start)
    return re.findall(r"'([^']+)'", text[start:end])


def test_every_write_route_audits_its_change():
    writes = [(verb, node) for verb, node in routes(SERVICE)
              if verb in ("post", "put", "patch", "delete")]
    assert {verb for verb, _ in writes} == {"post"}, \
        "DR-WORK-04 adds no update or delete route"
    assert len(writes) == 4, [node.name for _, node in writes]
    for verb, node in writes:
        assert "record_audit" in called_names(node), node.name


def test_every_write_route_asks_for_a_capability_from_the_server():
    for verb, node in routes(SERVICE):
        if verb not in ("post", "put", "patch", "delete"):
            continue
        assert "require_permission" in called_names(node), node.name


def test_the_approval_cannot_run_without_the_impact_acknowledgement():
    source = SERVICE.read_text(encoding="utf-8")
    # The count is required on the schema, not optional with a default of zero.
    assert re.search(r"acknowledge_impact: int\s*\n", source)
    # And the row is locked before the count is recomputed.
    assert "with_for_update()" in source
    assert "impact_mismatch" in source


def test_the_service_never_mutates_an_appointment():
    """Rule 6 of the work order, asserted at the source level.

    The module imports ``Appointment`` to *read* it.  A future edit that started
    cancelling, moving or re-stamping appointments would have to construct one,
    assign one of its columns, or delete it — all of those patterns are refused
    here, so the promise cannot erode quietly.  The check is on the syntax tree,
    not on the text: reading ``appointment.status`` into a payload is the
    intended behaviour and must not be mistaken for writing it.
    """
    tree = ast.parse(SERVICE.read_text(encoding="utf-8"))

    def assigned_attributes(root: str) -> list:
        found = []
        for node in ast.walk(tree):
            targets = []
            if isinstance(node, ast.Assign):
                targets = node.targets
            elif isinstance(node, ast.AugAssign):
                targets = [node.target]
            for target in targets:
                if (isinstance(target, ast.Attribute)
                        and isinstance(target.value, ast.Name)
                        and target.value.id == root):
                    found.append(target.attr)
        return found

    for root in ("appointment", "appt"):
        assert assigned_attributes(root) == [], root
    # Nothing is constructed and nothing is deleted.
    assert "Appointment(" not in SERVICE.read_text(encoding="utf-8")
    assert ".delete(" not in SERVICE.read_text(encoding="utf-8")
    assert "status_history" not in SERVICE.read_text(encoding="utf-8")


def test_scope_is_never_taken_from_the_request_body():
    source = SERVICE.read_text(encoding="utf-8")
    for forbidden in ("data.organization_id", "data.doctor_id",
                      "data.branch_id", "data.schedule_id", "data.status"):
        assert forbidden not in source, forbidden
    # The three scope facts come from the schedule row the route addresses.
    assert "doctor_id=schedule.doctor_id" in source
    assert "branch_id=schedule.branch_id" in source
    assert "organization_id=auth.organization_id" in source
    assert "ScheduleChangeRequest.organization_id == auth.organization_id" \
        in source


def test_the_migration_is_forward_only_idempotent_and_refuses_to_delete():
    source = MIGRATION.read_text(encoding="utf-8")
    assert "revision: str = 'd1a4c7e92b38'" in source
    assert down_revisions(source) == ["c9a2f4b8d1e7"]
    assert "has_table" in source                  # idempotent create
    assert "IF NOT EXISTS" in source              # idempotent indexes
    assert "refusing to downgrade" in source      # never deletes history
    assert "SELECT count(*)" in source
    # Nothing is altered or rewritten outside the new table.
    for forbidden in ("op.alter_column", "op.drop_column", "UPDATE "):
        assert forbidden not in source, forbidden


def test_the_new_revision_is_the_single_head_of_the_chain():
    versions = BACKEND / "alembic" / "versions"
    revisions, referenced = set(), set()
    for path in versions.glob("*.py"):
        text = path.read_text(encoding="utf-8")
        match = re.search(r"^revision: str = '([^']+)'", text, re.M)
        if match:
            revisions.add(match.group(1))
        referenced.update(down_revisions(text))
    heads = revisions - referenced
    # Pin the repository's *current* head set; VS-12 chained f4b2d8e6a1c9
    # (account_verification_challenges) onto VS-11's d7c1e9f4a2b6, so this module's
    # own d1a4c7e92b38 has not been the head for some time. Moving the pin is a
    # one-line act; merging or re-basing the chain is a migration decision.
    assert heads == {"f4b2d8e6a1c9"}, heads


def test_the_model_and_the_migration_declare_the_same_table_once():
    models = MODEL.read_text(encoding="utf-8")
    assert models.count('__tablename__ = "schedule_change_requests"') == 1
    source = MIGRATION.read_text(encoding="utf-8")
    # Every modelled column is created by the migration.
    for column in ScheduleChangeRequest.__table__.columns.keys():
        assert f"'{column}'" in source, column
