"""W4.4 — the operational report CSV export, without a database.

The export is required to (a) carry the same figures the screen shows, (b) refuse
to be a second query, (c) survive a spreadsheet without executing anything in it,
and (d) keep Bangla intact.  Three of those four are properties of a pure function
over a payload, so this module pins them on a host with no PostgreSQL — which is
the state of this host (blocker **B-5**).

The fourth — permissions and tenant scoping over HTTP — needs the route to talk to
a database, and lives in ``test_report_export_api.py``; it is recorded as BLOCKED
until PostgreSQL answers, never as passing.

What is read from the backend source rather than trusted:

* the route's capability, from the AST of ``appointment/reports.py`` — a
  decorator-level ``Depends(require_permission("appointment.read"))`` on *both*
  routes, so hiding a button in the browser can never be the boundary;
* the absence of any query in the CSV handler, so it cannot become a second
  report;
* the header row and the metric vocabulary, so a renamed column cannot slip past
  the screen's export action unnoticed.
"""

import ast
import csv
import io
import pathlib
from datetime import date

import pytest

from appointment import report_export as x

#: This module deliberately imports **only** ``report_export`` (stdlib-only) so it
#: runs on a bare Python as well as in the service image.  The routes in
#: ``reports.py`` are asserted from their source with ``ast``, never by importing
#: them, because importing the module pulls FastAPI and a database engine into a
#: test that must not need either.
REPORTS_PY = pathlib.Path(__file__).resolve().parents[1] / "appointment" / "reports.py"
REPORTS_SRC = REPORTS_PY.read_text(encoding="utf-8")
REPORTS_TREE = ast.parse(REPORTS_SRC)

#: A payload shaped exactly like ``/api/v1/reports/operational``.
PAYLOAD = {
    "from": "2026-03-10", "to": "2026-03-10", "facility_today": "2026-03-10",
    "branch_id": "b-a", "requested_branch_id": None, "doctor_id": None,
    "appointments": {
        "total": 6,
        "by_day": [{"date": "2026-03-10", "count": 6}],
        "by_doctor": [{"doctor_id": "d-1", "count": 4},
                      {"doctor_id": "d-2", "count": 2}],
        "by_branch": [{"branch_id": "b-a", "count": 6}],
    },
    "status_counts": {"BOOKED": 4, "COMPLETED": 1, "CANCELLED": 1,
                      "NO_SHOW": 0, "CHECKED_IN": 0, "IN_QUEUE": 0,
                      "IN_CONSULTATION": 0, "AWAITING_CONFIRMATION": 0,
                      "CONFIRMED": 0, "RESCHEDULED": 0},
    "br43": {"booked": 4, "completed": 1, "cancelled": 1, "no_show": 0,
             "present": 0},
    "walk_ins": 1,
    "booking_sources": [{"source": "reception", "count": 3},
                        {"source": "walk_in", "count": 1},
                        {"source": "online", "count": 2}],
    "queue_activity": {
        "entries": 2,
        "by_status": {"waiting": 1, "completed": 1},
        "by_source": [{"source": "appointment", "count": 2}],
        "calls": 1, "transitions": 3,
        "avg_wait_minutes": 14.5, "avg_service_minutes": None,
    },
    "utilisation": {
        "capacity": 10, "claimed": 6, "unscheduled": 1, "percent": 60.0,
        "days": 1,
        "by_doctor": [
            {"doctor_id": "d-1", "capacity": 8, "claimed": 4,
             "unscheduled": 1, "percent": 50.0},
            {"doctor_id": "d-2", "capacity": 2, "claimed": 2,
             "unscheduled": 0, "percent": 100.0},
        ],
    },
    "reconciliation": {
        "appointments_total": 6, "status_sum": 6, "by_day_sum": 6,
        "by_doctor_sum": 6, "by_branch_sum": 6, "booking_sources_sum": 6,
        "queue_entries": 2, "queue_status_sum": 2,
    },
}


def payload(**overrides):
    """A copy of :data:`PAYLOAD` with top-level keys replaced."""
    body = dict(PAYLOAD)
    body.update(overrides)
    return body


def parsed(text):
    """The document as rows, with the BOM removed and the CSV rules applied."""
    return list(csv.reader(io.StringIO(text.lstrip(x.BOM))))


def cells(text):
    """Every cell of every row, header excluded."""
    return [cell for row in parsed(text)[1:] for cell in row]


def value_of(text, section, metric, key=""):
    """The value cell for one ``(section, metric, key)``; fails if absent."""
    for row in parsed(text)[1:]:
        if row[0] == section and row[1] == metric and row[2] == key:
            return row[3]
    raise AssertionError("no row %s/%s/%s" % (section, metric, key))


def section_rows(text, section):
    """Every row of one section, in document order."""
    return [row for row in parsed(text)[1:] if row[0] == section]


# ---------------------------------------------------------------------------
# Shape — one stable table, whatever the report contains
# ---------------------------------------------------------------------------

def test_the_header_is_the_same_four_names_in_the_same_order():
    assert x.CSV_HEADER == ("section", "metric", "key", "value")
    assert parsed(x.render_report_csv(PAYLOAD))[0] == ["section", "metric", "key", "value"]


def test_every_row_carries_exactly_four_cells():
    rows = parsed(x.render_report_csv(PAYLOAD))
    assert rows
    assert [row for row in rows if len(row) != 4] == []


def test_the_headings_are_language_neutral_identifiers():
    """A translator must never be able to move a column."""
    for name in x.CSV_HEADER:
        assert name.isascii(), name
        assert name.isidentifier(), name


# ---------------------------------------------------------------------------
# Fidelity — the exported figures are the payload's figures
# ---------------------------------------------------------------------------

def test_the_headline_figures_are_the_headline_figures():
    document = x.render_report_csv(PAYLOAD)
    for name, count in PAYLOAD["br43"].items():
        assert value_of(document, "headline", name) == str(count), name


def test_the_appointment_total_is_the_published_total():
    assert value_of(x.render_report_csv(PAYLOAD), "appointments", "total") == "6"


def test_the_status_rows_keep_the_servers_order():
    rows = section_rows(x.render_report_csv(PAYLOAD), "status")
    assert [row[2] for row in rows] == list(PAYLOAD["status_counts"])


def test_every_counted_dimension_sums_to_the_exported_total():
    """The reconciliation the screen performs, re-checked on the file itself."""
    document = x.render_report_csv(PAYLOAD)
    total = int(value_of(document, "appointments", "total"))
    for section in ("appointments_by_day", "appointments_by_doctor",
                    "appointments_by_branch", "status", "booking_source"):
        counted = sum(int(row[3]) for row in section_rows(document, section))
        assert counted == total, "%s sums to %d, total is %d" % (section, counted, total)
    assert int(value_of(document, "walk_ins", "count")) == 1


def test_the_queue_status_rows_sum_to_the_queue_entry_count():
    document = x.render_report_csv(PAYLOAD)
    counted = sum(int(row[3]) for row in section_rows(document, "queue_status"))
    assert counted == int(value_of(document, "queue", "entries"))


def test_the_utilisation_table_has_one_row_per_figure_per_doctor():
    document = x.render_report_csv(PAYLOAD)
    rows = section_rows(document, "utilisation_by_doctor")
    assert len(rows) == (len(PAYLOAD["utilisation"]["by_doctor"])
                         * len(x.UTILISATION_METRICS))
    assert value_of(document, "utilisation_by_doctor", "percent", "d-2") == "100.0"


def test_the_reconciliation_rows_are_the_published_reconciliation():
    document = x.render_report_csv(PAYLOAD)
    for name, value in PAYLOAD["reconciliation"].items():
        assert value_of(document, "reconciliation", name) == str(value), name
    assert [row[1] for row in section_rows(document, "reconciliation")] == list(
        x.RECONCILIATION_ORDER)


def test_the_scope_is_written_into_the_file():
    """A file on a disk must say which range and branch it describes."""
    document = x.render_report_csv(PAYLOAD)
    assert value_of(document, "report", "from") == "2026-03-10"
    assert value_of(document, "report", "to") == "2026-03-10"
    assert value_of(document, "report", "facility_today") == "2026-03-10"
    assert value_of(document, "report", "branch_id") == "b-a"
    # Not requested, so empty rather than a guess at the caller's own branch.
    assert value_of(document, "report", "requested_branch_id") == ""
    assert value_of(document, "report", "doctor_id") == ""


def test_a_figure_the_payload_withholds_is_empty_not_zero():
    """``avg_service_minutes`` is ``None``; 0 would claim a zero-minute service."""
    assert value_of(x.render_report_csv(PAYLOAD), "queue", "avg_service_minutes") == ""


def test_a_true_zero_is_written_as_zero():
    assert value_of(x.render_report_csv(PAYLOAD), "headline", "no_show") == "0"


def test_a_decimal_figure_keeps_its_published_precision():
    document = x.render_report_csv(PAYLOAD)
    assert value_of(document, "queue", "avg_wait_minutes") == "14.5"
    assert value_of(document, "utilisation", "percent") == "60.0"


def test_an_empty_report_is_a_valid_file_with_zero_totals():
    """Empty results must download as an empty report, not as a broken one."""
    empty = {
        "from": "2026-04-01", "to": "2026-04-01", "facility_today": "2026-04-01",
        "branch_id": None, "requested_branch_id": None, "doctor_id": None,
        "appointments": {"total": 0, "by_day": [], "by_doctor": [], "by_branch": []},
        "status_counts": {"BOOKED": 0, "COMPLETED": 0},
        "br43": {"booked": 0, "completed": 0, "cancelled": 0, "no_show": 0,
                 "present": 0},
        "walk_ins": 0, "booking_sources": [],
        "queue_activity": {"entries": 0, "by_status": {}, "by_source": [],
                           "calls": 0, "transitions": 0,
                           "avg_wait_minutes": None, "avg_service_minutes": None},
        "utilisation": {"capacity": 0, "claimed": 0, "unscheduled": 0,
                        "percent": None, "days": 1, "by_doctor": []},
        "reconciliation": {"appointments_total": 0, "status_sum": 0},
    }
    text = x.render_report_csv(empty)
    rows = parsed(text)
    assert rows[0] == list(x.CSV_HEADER)
    assert value_of(text, "appointments", "total") == "0"
    assert value_of(text, "headline", "booked") == "0"
    # No dimension rows at all, and the undefined percentage stays blank.
    assert section_rows(text, "appointments_by_doctor") == []
    assert value_of(text, "utilisation", "percent") == ""
    assert [row for row in rows if len(row) != 4] == []


# ---------------------------------------------------------------------------
# Formula injection — the file must be inert when it is opened
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("trigger", ["=", "+", "-", "@", "\t", "\r"])
def test_a_cell_that_starts_a_formula_is_neutralised(trigger):
    assert x.safe_cell(trigger + "1+1") == "'" + trigger + "1+1"


def test_a_leading_space_does_not_smuggle_a_formula():
    """Some readers trim spaces before deciding a cell is a formula."""
    assert x.safe_cell("   =cmd|' /C calc'!A0").startswith("'   =")


def test_a_bom_smuggled_into_a_value_cannot_hide_a_formula():
    assert x.safe_cell(x.BOM + "=1+1") == "'=1+1"


def test_ordinary_values_are_not_prefixed():
    for value in ("reception", "2026-03-10", "b-a", "d-1", "রিসেপশন", ""):
        assert x.safe_cell(value) == value, value


def test_a_payload_value_cannot_execute_when_the_file_is_opened():
    hostile = payload(booking_sources=[
        {"source": '=HYPERLINK("http://evil.example","click")', "count": 1},
        {"source": "@SUM(1+1)", "count": 1},
        {"source": "+1", "count": 1},
        {"source": "-1+1", "count": 1},
    ])
    document = x.render_report_csv(hostile)
    keys = [row[2] for row in section_rows(document, "booking_source")]
    assert len(keys) == 4
    for key in keys:
        assert key.startswith("'"), key
        assert key[1] in x.TRIGGER_CHARS, key
    # And, exhaustively: no cell anywhere in the file starts a formula.
    for cell in cells(document):
        assert cell.lstrip(" ")[:1] not in x.TRIGGER_CHARS, cell


def test_the_guard_covers_every_column_not_only_the_obvious_one():
    """An id in the key column is as dangerous as a value in the value column."""
    document = x.render_report_csv(payload(branch_id="=1+1", doctor_id="@x"))
    assert value_of(document, "report", "branch_id") == "'=1+1"
    assert value_of(document, "report", "doctor_id") == "'@x"


# ---------------------------------------------------------------------------
# Escaping — the format's rules, not a regular expression of our own
# ---------------------------------------------------------------------------

def test_commas_quotes_and_newlines_survive_the_round_trip():
    document = x.render_report_csv(payload(booking_sources=[
        {"source": "a,b", "count": 1},
        {"source": 'he said "hi"', "count": 1},
        {"source": "line1\nline2", "count": 1},
    ]))
    # The file is still four columns per row, whatever the values contained.
    assert [row for row in parsed(document) if len(row) != 4] == []
    assert [row[2] for row in section_rows(document, "booking_source")] == [
        "a,b", 'he said "hi"', "line1\nline2"]
    # RFC 4180 quoting: the comma field quoted, the embedded quotes doubled.
    assert '"a,b"' in document
    assert '""hi""' in document


def test_rows_end_with_crlf_as_the_format_specifies():
    document = x.render_report_csv(PAYLOAD)
    assert document.endswith(x.LINE_TERMINATOR)
    # Every newline in it is part of a CRLF pair (no bare LF, no bare CR).
    assert document.count("\n") == document.count("\r\n")


def test_a_semicolon_or_pipe_needs_no_quoting():
    """Documents that the delimiter is the comma; nothing else is special."""
    document = x.render_report_csv(payload(booking_sources=[
        {"source": "a;b|c", "count": 1}]))
    assert '"a;b|c"' not in document
    assert section_rows(document, "booking_source")[0][2] == "a;b|c"


# ---------------------------------------------------------------------------
# Unicode — Bangla must arrive intact
# ---------------------------------------------------------------------------

def test_bangla_survives_the_round_trip_byte_for_byte():
    bangla = "রিসেপশন ডেস্ক"
    document = x.render_report_csv(payload(booking_sources=[
        {"source": bangla, "count": 3}]))
    assert bangla.encode("utf-8") in document.encode("utf-8")
    assert [row[2] for row in section_rows(document, "booking_source")] == [bangla]


def test_the_file_announces_utf8_with_a_byte_order_mark():
    """The BOM is what makes Excel read the file as UTF-8 rather than as ANSI."""
    document = x.render_report_csv(PAYLOAD)
    assert document.startswith(x.BOM)
    assert document.encode("utf-8")[:3] == b"\xef\xbb\xbf"
    assert x.MEDIA_TYPE == "text/csv; charset=utf-8"


def test_a_bangla_value_does_not_disturb_the_structure():
    document = x.render_report_csv(payload(
        doctor_id="ডাক্তার-১",
        booking_sources=[{"source": "ওয়াক-ইন", "count": 2}]))
    assert [row for row in parsed(document) if len(row) != 4] == []
    assert value_of(document, "report", "doctor_id") == "ডাক্তার-১"


# ---------------------------------------------------------------------------
# Larger datasets — nothing is dropped, nothing is reordered
# ---------------------------------------------------------------------------

def test_a_year_of_days_and_hundreds_of_doctors_are_all_written_once():
    first = date(2026, 1, 1).toordinal()
    days = [{"date": date.fromordinal(first + i).isoformat(), "count": i % 7}
            for i in range(366)]
    doctors = [{"doctor_id": "d-%03d" % i, "count": i % 5} for i in range(250)]
    big = payload(appointments={
        "total": sum(day["count"] for day in days),
        "by_day": days,
        "by_doctor": doctors,
        "by_branch": [{"branch_id": "b-a", "count": 1}],
    })
    document = x.render_report_csv(big)
    day_rows = section_rows(document, "appointments_by_day")
    doctor_rows = section_rows(document, "appointments_by_doctor")
    assert len(day_rows) == 366
    assert len({row[2] for row in day_rows}) == 366
    assert len(doctor_rows) == 250
    assert [row for row in parsed(document) if len(row) != 4] == []
    # Order is the payload's order, first and last included.
    assert day_rows[0][2] == "2026-01-01"
    assert day_rows[-1][2] == date.fromordinal(first + 365).isoformat()
    assert doctor_rows[-1][2] == "d-249"
    # The exported day counts still add up to the exported total.
    assert (sum(int(row[3]) for row in day_rows)
            == int(value_of(document, "appointments", "total")))


# ---------------------------------------------------------------------------
# Filename and headers
# ---------------------------------------------------------------------------

def test_the_filename_is_iso_dated_and_ascii():
    assert x.download_filename("2026-03-10", "2026-03-10") == \
        "amsdp-operational-report_2026-03-10.csv"
    assert x.download_filename("2026-03-01", "2026-03-10") == \
        "amsdp-operational-report_2026-03-01_to_2026-03-10.csv"
    name = x.download_filename(date(2026, 3, 10), date(2026, 3, 12))
    assert name == "amsdp-operational-report_2026-03-10_to_2026-03-12.csv"
    assert name.isascii()


def test_a_day_and_a_range_never_share_a_filename():
    """Two different filters must not overwrite each other in a download folder."""
    assert x.download_filename("2026-03-10", "2026-03-10") != \
        x.download_filename("2026-03-10", "2026-03-11")


def test_an_unusable_date_degrades_to_unknown_rather_than_a_lie():
    assert "unknown" in x.download_filename("not-a-date", "2026-03-10")
    assert "unknown" in x.download_filename(None, None)


def test_content_disposition_is_a_whitelist_not_a_quote():
    header = x.content_disposition('a"b\r\nc.csv')
    assert header.startswith('attachment; filename="')
    assert header.endswith('.csv"')
    assert "\r" not in header and "\n" not in header
    # A path cannot be suggested, and a traversal cannot survive.
    for hostile in ("../../etc/passwd", "..\\..\\windows\\system32", ""):
        built = x.content_disposition(hostile)
        assert "/" not in built and "\\" not in built, built
        assert ".." not in built, built
        assert built.endswith('.csv"')


# ---------------------------------------------------------------------------
# The source contract — checked from the AST, so it needs no import and cannot
# be satisfied by a comment
# ---------------------------------------------------------------------------

def _function(name):
    for node in ast.walk(REPORTS_TREE):
        if isinstance(node, ast.FunctionDef) and node.name == name:
            return node
    raise AssertionError("reports.py has no function %s" % name)


def _capabilities(func):
    """Every literal capability this function's ``Depends(...)`` defaults demand."""
    caps = []
    defaults = list(func.args.defaults) + [d for d in func.args.kw_defaults
                                           if d is not None]
    for default in defaults:
        for node in ast.walk(default):
            if (isinstance(node, ast.Call)
                    and getattr(node.func, "id", None) == "require_permission"):
                caps.append(ast.literal_eval(node.args[0]))
    return caps


def _called_names(func):
    names = set()
    for node in ast.walk(func):
        if isinstance(node, ast.Call):
            name = getattr(node.func, "id", None) or getattr(node.func, "attr", None)
            if name:
                names.add(name)
    return names


def test_the_export_is_a_get_route_on_the_reports_router():
    func = _function("operational_report_csv")
    paths = [ast.literal_eval(dec.args[0]) for dec in func.decorator_list
             if isinstance(dec, ast.Call) and getattr(dec.func, "attr", None) == "get"]
    assert paths == ["/operational.csv"]
    assert 'APIRouter(prefix="/api/v1/reports"' in REPORTS_SRC


def test_both_routes_are_gated_by_the_same_server_side_capability():
    """The boundary is the dependency, never a hidden button in the browser."""
    screen = _capabilities(_function("operational_report"))
    export = _capabilities(_function("operational_report_csv"))
    assert screen == ["appointment.read"]
    assert export == screen


def test_the_export_route_has_no_query_of_its_own():
    """One computation, two renderings: the export cannot drift from the screen."""
    func = _function("operational_report_csv")
    called = _called_names(func)
    assert "_build_report" in called
    assert "render_report_csv" in called
    for forbidden in ("SessionFactory", "query", "execute", "scalar", "scalars"):
        assert forbidden not in called, forbidden
    body = ast.get_source_segment(REPORTS_SRC, func)
    assert "select(" not in body and "func." not in body


def test_the_screen_route_is_the_same_computation_rendered_as_json():
    func = _function("operational_report")
    assert "_build_report" in _called_names(func)


def test_the_renderer_imports_nothing_that_could_reach_around_the_payload():
    """Stdlib only: it is handed a payload, so it has no way to ask for more."""
    tree = ast.parse(pathlib.Path(x.__file__).read_text(encoding="utf-8"))
    imported = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imported.update(alias.name.split(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            imported.add(node.module.split(".")[0])
    allowed = {"__future__", "csv", "io", "re", "datetime", "typing"}
    assert imported <= allowed, imported - allowed


def test_the_download_is_not_cacheable():
    body = ast.get_source_segment(REPORTS_SRC, _function("operational_report_csv"))
    assert '"Cache-Control": "no-store"' in body
    assert '"X-Content-Type-Options": "nosniff"' in body
    assert "Content-Disposition" in body


def test_no_forbidden_figure_is_exported():
    """BR §43 permits operational counts only — no money, no performance metric."""
    rows = x.build_rows(PAYLOAD)
    banned = ("revenue", "amount", "billing", "payment", "price", "taka",
              "score", "rating", "rank", "performance", "profit")
    for row in rows:
        for name in (row[0], row[1]):
            assert not any(word in name.lower() for word in banned), name
