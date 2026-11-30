"""W4.4 — the operational report as a CSV file (MP-23 / BR §43).

**A rendering, not a second report.**  ``reports.py::_build_report`` computes the
payload the screen reads; this module turns *that payload* into rows.  It opens no
session, reads no table and counts nothing of its own, so an exported total cannot
disagree with the number on the screen for the same filters — there is only one
place the numbers come from.  ``tests/test_report_export.py`` asserts the second
half of that with an AST guard: the CSV route must call the shared builder and
must contain no query of its own.

**Shape: long, not wide.**  BR §43's report has five dimensions with five
different shapes (status counts, per-day counts, per-doctor rows, queue metrics,
utilisation percentages).  A wide table would need a column per dimension and
leave most of them empty, and adding a doctor would silently change the header.
The export is therefore one stable four-column table::

    section,metric,key,value

``section`` is the report dimension (``report``, ``headline``, ``status``, …),
``metric`` the figure inside it (``count``, ``capacity``, ``avg_wait_minutes``,
…), ``key`` the dimension value the figure belongs to (a date, a status, a
branch id) and empty for a scalar.  Both headings are **language-neutral
identifiers**, so a spreadsheet, a script or a test can rely on them and a
translation can never move a column.

**Dates are ISO 8601** (``YYYY-MM-DD``), the same form the API and the screen
use.  The report carries no timestamps at all, so no time format is invented
here; the minutes figures are decimal minutes to one decimal place, exactly as
published.  An empty ``value`` means **"no figure"** — a percentage whose
denominator is undefined — and never 0, matching the screen's dash.

**Unicode.**  The file is UTF-8 with a byte-order mark, written through
``csv.writer`` so quoting and escaping are RFC 4180's rather than hand-rolled.
The BOM is what makes Excel read the file as UTF-8 instead of the local code
page, so Bangla text in a booking source or an identifier survives the round
trip instead of arriving as mojibake.

**Formula injection.**  A cell whose first non-space character is ``=``, ``+``,
``-``, ``@``, a tab or a carriage return is executed by Excel, LibreOffice and
Google Sheets when the file is opened.  ``safe_cell`` prefixes such a cell with an
apostrophe, which every one of them reads as "this is text" without displaying
it.  The guard is applied to **every** cell rather than to the columns believed to
be text, because the injection vector is the *value* (a branch id, a booking
source) and not the column.  The cost is stated rather than hidden: a genuinely
negative number would be rendered as text, which this report never produces —
every figure in it is a count, a duration or a percentage of a count, and all are
non-negative.
"""

import csv
import io
import re
from datetime import date as date_cls
from typing import Any, Dict, Iterable, List, Sequence

#: The one header row, ever.  Stable, language-neutral, never reordered.
CSV_HEADER = ("section", "metric", "key", "value")

#: ``text/csv`` with an explicit charset; the bytes carry the same declaration.
MEDIA_TYPE = "text/csv; charset=utf-8"

#: Byte-order mark.  Excel needs it to decode UTF-8 (Bangla) correctly.
BOM = "\ufeff"

#: RFC 4180 line ending, which every spreadsheet reader accepts.
LINE_TERMINATOR = "\r\n"

#: Characters that make a spreadsheet treat a cell as a formula.
TRIGGER_CHARS = ("=", "+", "-", "@", "\t", "\r")

#: The prefix that turns a formula into text in Excel, LibreOffice and Sheets.
TEXT_PREFIX = "'"

#: `YYYY-MM-DD`, the only date form this module will put in a filename.
_ISO_DAY = re.compile(r"\A\d{4}-\d{2}-\d{2}\Z")


def _text(value: Any) -> str:
    """One payload value as a cell.  ``None`` is "no figure", not zero."""
    return "" if value is None else str(value)


def safe_cell(value: Any) -> str:
    """Neutralise a cell that a spreadsheet would otherwise execute.

    Applied to every cell, header included.  A leading space does not save a
    cell — ``" =1+1"`` is still evaluated by some readers — so the probe skips
    spaces before testing the trigger characters.
    """
    text = _text(value)
    if text.startswith(BOM):
        text = text[len(BOM):]
    if text.lstrip(" ")[:1] in TRIGGER_CHARS:
        return TEXT_PREFIX + text
    return text


# ---------------------------------------------------------------------------
# The rows
# ---------------------------------------------------------------------------

#: Headline figures in the order BR §43 lists them.  Read from the payload, never
#: recomputed: a figure the endpoint stops publishing disappears here too, rather
#: than quietly becoming a zero in a spreadsheet.
HEADLINE_ORDER = ("booked", "completed", "cancelled", "no_show", "present")

#: Queue metrics, in the order the endpoint publishes them.
QUEUE_METRICS = ("entries", "calls", "transitions",
                 "avg_wait_minutes", "avg_service_minutes")

#: Per-doctor utilisation figures, in the order the screen's table shows them.
UTILISATION_METRICS = ("capacity", "claimed", "unscheduled", "percent")

#: The reconciliation identities, in the order the module states them.
RECONCILIATION_ORDER = ("appointments_total", "status_sum", "by_day_sum",
                        "by_doctor_sum", "by_branch_sum", "booking_sources_sum",
                        "queue_entries", "queue_status_sum")


def build_rows(payload: Dict[str, Any]) -> List[List[str]]:
    """The report payload as CSV rows, in the screen's reading order.

    Every row is ``[section, metric, key, value]``.  The walk is *defensive about
    absence and never about invention*: a dimension the payload omits simply
    contributes no rows (it is not zero-filled here — the endpoint already
    publishes zeroes where zeroes are true), and a scalar the payload omits
    contributes an empty value rather than a made-up number.
    """
    body = payload or {}
    appointments = body.get("appointments") or {}
    queue = body.get("queue_activity") or {}
    utilisation = body.get("utilisation") or {}
    rows: List[List[str]] = []

    def add(section: str, metric: str, value: Any = None, key: Any = "") -> None:
        rows.append([section, metric, _text(key), _text(value)])

    # -- scope: what these figures cover ------------------------------------
    add("report", "from", body.get("from"))
    add("report", "to", body.get("to"))
    add("report", "facility_today", body.get("facility_today"))
    add("report", "branch_id", body.get("branch_id"))
    add("report", "requested_branch_id", body.get("requested_branch_id"))
    add("report", "doctor_id", body.get("doctor_id"))

    # -- the four BR §43 headline counts, plus those present in the facility --
    br43 = body.get("br43") or {}
    for name in HEADLINE_ORDER:
        add("headline", name, br43.get(name))

    add("appointments", "total", appointments.get("total"))

    # -- the three appointment dimensions, each one GROUP BY in the payload --
    for row in appointments.get("by_day") or []:
        add("appointments_by_day", "count", row.get("count"), row.get("date"))
    for row in appointments.get("by_doctor") or []:
        add("appointments_by_doctor", "count", row.get("count"), row.get("doctor_id"))
    for row in appointments.get("by_branch") or []:
        add("appointments_by_branch", "count", row.get("count"), row.get("branch_id"))

    # -- status counts, in the server's lifecycle order ----------------------
    for status, count in (body.get("status_counts") or {}).items():
        add("status", "count", count, status)

    # -- walk-ins and booking sources ----------------------------------------
    add("walk_ins", "count", body.get("walk_ins"))
    for row in body.get("booking_sources") or []:
        add("booking_source", "count", row.get("count"), row.get("source"))

    # -- queue activity -------------------------------------------------------
    for metric in QUEUE_METRICS:
        add("queue", metric, queue.get(metric))
    for state, count in (queue.get("by_status") or {}).items():
        add("queue_status", "count", count, state)
    for row in queue.get("by_source") or []:
        add("queue_source", "count", row.get("count"), row.get("source"))

    # -- schedule utilisation -------------------------------------------------
    for metric in UTILISATION_METRICS:
        add("utilisation", metric, utilisation.get(metric))
    for row in utilisation.get("by_doctor") or []:
        for metric in UTILISATION_METRICS:
            add("utilisation_by_doctor", metric, row.get(metric), row.get("doctor_id"))

    # -- the identities the screen checks before it says "reconciles" ---------
    reconciliation = body.get("reconciliation") or {}
    for name in RECONCILIATION_ORDER:
        add("reconciliation", name, reconciliation.get(name))

    return rows


# ---------------------------------------------------------------------------
# The file
# ---------------------------------------------------------------------------

def render_csv(rows: Iterable[Sequence[Any]]) -> str:
    """Rows as a complete CSV document: BOM, header, RFC 4180 line endings.

    ``csv.writer`` does the quoting, so a value containing a comma, a double quote
    or a newline is escaped by the format's own rules instead of by a regular
    expression written here.  ``safe_cell`` runs on every cell first.
    """
    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator=LINE_TERMINATOR,
                        quoting=csv.QUOTE_MINIMAL)
    writer.writerow([safe_cell(cell) for cell in CSV_HEADER])
    for row in rows:
        writer.writerow([safe_cell(cell) for cell in row])
    return BOM + buffer.getvalue()


def render_report_csv(payload: Dict[str, Any]) -> str:
    """The single entry point: a report payload in, a CSV document out."""
    return render_csv(build_rows(payload))


def _day_text(value: Any) -> str:
    """A filename-safe day.  An unusable value degrades to ``unknown``, never a lie."""
    text = value.isoformat() if isinstance(value, date_cls) else str(value or "")
    if len(text) > 10 and text[10] in "T ":
        text = text[:10]
    return text if _ISO_DAY.match(text) else "unknown"


def download_filename(d0: Any, d1: Any) -> str:
    """The file a browser saves: ASCII, dated, and different for a day and a range."""
    first, last = _day_text(d0), _day_text(d1)
    if first == last:
        return "amsdp-operational-report_%s.csv" % first
    return "amsdp-operational-report_%s_to_%s.csv" % (first, last)


def content_disposition(filename: str) -> str:
    """A ``Content-Disposition`` value built from a whitelist, not from a quote.

    The name is reduced to ``[A-Za-z0-9._-]`` before it enters the header, so a
    carriage return, a quote or a path separator in an id or a date cannot break
    the header or suggest a directory.
    """
    safe = re.sub(r"[^A-Za-z0-9._-]", "_", str(filename or "")).strip("._") or "report"
    if not safe.lower().endswith(".csv"):
        safe += ".csv"
    return 'attachment; filename="%s"' % safe
