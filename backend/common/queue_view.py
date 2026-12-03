"""How a queue reads to the outside world - one definition, several surfaces.

Three surfaces answer "who is this doctor seeing now?" from the same table:
the waiting-room board (:mod:`queuing.display`), the patient's tracking page
(``appointment/tracking.py``) and, indirectly, the staff queue list. W3.1 asks
that they agree, so the *sets* and the *preference order* live here instead of
being retyped in each route.

The rule is small on purpose:

* an entry is **live** while it is waiting, called, in consultation or skipped -
  those are the statuses a board may publish;
* "**currently serving**" means the patient in consultation, otherwise the lowest
  position patient who has been called, otherwise the first live entry. A patient
  who has been *called* but not yet started has not displaced the consultation,
  which is why the consultation wins.

Nothing here queries a database or knows about a tenant: the callers own the
query and hand in ordered rows, exactly as ``common/locations.py`` does for a
room snapshot.
"""

#: Statuses a public or staff surface may show as part of today's queue.
ACTIVE_QUEUE_STATUSES = ("waiting", "called", "in_consultation", "skipped")

#: Statuses that still count towards "people waiting" on a board.
WAITING_QUEUE_STATUSES = ("waiting", "called", "skipped")

#: Every status a queue entry can hold, in lifecycle order.  DR-SCOPE-02: the
#: dashboard and the queue page must report the *same* breakdown, so the list and
#: the counting live here rather than in each route.
ALL_QUEUE_STATUSES = ("waiting", "called", "in_consultation", "skipped",
                      "completed", "cancelled", "no_show")


def status_counts(entries) -> dict:
    """``{status: count}`` for a page of queue entries — every status present.

    DR-SCOPE-02.  The live finding: the dashboard tile labelled *Waiting* showed
    ``queue_length`` (every live entry, including ``called`` and
    ``in_consultation``), while the queue page showed the entries themselves — so
    "2 waiting" beside one waiting and one called row read as a contradiction.
    Nothing was miscounted; the figure was *named* for one status and computed
    from four.

    This helper answers the question the name asks: how many entries are in each
    status.  ``active`` is the sum of :data:`ACTIVE_QUEUE_STATUSES`, which is the
    population a waiting-room board publishes — a different figure from
    ``waiting``, and both are now reported instead of one standing in for both.

    Statuses absent from *entries* are present with ``0``, so a client never has
    to decide whether a missing key means "none" or "not counted".
    """
    counts = {status: 0 for status in ALL_QUEUE_STATUSES}
    for entry in (entries or ()):
        status = getattr(entry, "status", None)
        if status in counts:
            counts[status] += 1
    counts["active"] = sum(counts[status] for status in ACTIVE_QUEUE_STATUSES)
    return counts

#: The order in which a live entry is chosen as "currently serving".
SERVING_PRIORITY = ("in_consultation", "called")


def serving_entry(entries):
    """The entry whose token a board should show as being served, or ``None``.

    ``entries`` must already be ordered by queue position (the callers all sort by
    it). The consultation wins over a mere call; if neither exists, the first live
    entry is shown so a board never goes blank while people are waiting.
    """
    rows = list(entries or ())
    for status in SERVING_PRIORITY:
        for entry in rows:
            if entry.status == status:
                return entry
    return rows[0] if rows else None


def serving_token(entries):
    """The token of :func:`serving_entry`, or ``None``.

    The board and the patient page publish this same string, which is what makes
    "the board says 004, my phone says 004" a property rather than a hope.
    """
    entry = serving_entry(entries)
    return entry.token if entry is not None else None
