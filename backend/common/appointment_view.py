"""How an appointment's status reads to a screen — one definition, several callers.

DR-WORK-01.  Two surfaces now answer "what is happening on this day?" from the
same rows:

* ``appointment/dashboard.py`` — the six tiles, the queue panel and the
  per-doctor roster (MP-22, Q-2, DR-SCOPE-02);
* ``appointment/worklist.py`` — the day's booking list a tile opens, and the
  upcoming/pending totals beside it.

DR-SCOPE-02's lesson was that a figure and the list beside it drifted apart
because each module carried its own copy of the counting rule (the *Waiting*
tile read four statuses while the queue page named one).  The day list is
*opened by* a tile, so the two must agree by construction: a tile reading 4 must
open a list of 4.  The buckets and the counting therefore live here, once.

The buckets are a *presentation* grouping, never a stored value: ``BOOKED`` and
``AWAITING_CONFIRMATION`` are one "scheduled" bucket because a receptionist reads
them as "not yet confirmed"; the raw status is always preserved on the row.  An
unrecognised status is counted under nothing (``bucket_of`` returns ``None``) —
it still appears in the list, it just cannot be claimed by a tile it does not
belong to.

Nothing here queries a database or knows about a tenant: callers own the query
and hand in rows, exactly as ``common/queue_view.py`` does.
"""

#: Every appointment status this product stores, in lifecycle order.  Kept here
#: so the day list can validate a ``status`` filter without importing the
#: appointment service (which would be a cycle).
APPOINTMENT_STATUSES = (
    "BOOKED", "AWAITING_CONFIRMATION", "CONFIRMED", "CHECKED_IN", "IN_QUEUE",
    "IN_CONSULTATION", "COMPLETED", "CANCELLED", "NO_SHOW", "RESCHEDULED",
)

#: Statuses that mean "booked, not yet in the building".  An *upcoming* or
#: *pending* total counts exactly these: a patient who has checked in is today's
#: work, not a future booking, and a cancelled or completed row is history.
PENDING_STATUSES = ("BOOKED", "AWAITING_CONFIRMATION", "CONFIRMED")

#: Presentation buckets, in the order the dashboard reads them.
BUCKET_KEYS = ("scheduled", "confirmed", "checked_in", "in_queue",
               "in_consultation", "completed", "cancelled", "no_show",
               "rescheduled")

#: Raw status → bucket.  ``None`` (absent) means the status is not presented as
#: a tile, which is a defect worth seeing rather than a value worth guessing.
STATUS_BUCKETS = {
    "BOOKED": "scheduled",
    "AWAITING_CONFIRMATION": "scheduled",
    "CONFIRMED": "confirmed",
    "CHECKED_IN": "checked_in",
    "IN_QUEUE": "in_queue",
    "IN_CONSULTATION": "in_consultation",
    "COMPLETED": "completed",
    "CANCELLED": "cancelled",
    "NO_SHOW": "no_show",
    "RESCHEDULED": "rescheduled",
}


def bucket_of(status):
    """The presentation bucket of one stored status, or ``None``."""
    return STATUS_BUCKETS.get(status)


def bucket_counts(appointments):
    """``{bucket: count}`` for a page of appointments — every bucket present.

    Absent buckets are present with ``0`` so a client never has to decide whether
    a missing key means "none" or "not counted".  ``total`` is the number of rows
    handed in, which is *not* the sum of the buckets when a row carries a status
    this module does not recognise — and that difference is deliberate: the list
    shows the row, the tile refuses to claim it.
    """
    counts = {key: 0 for key in BUCKET_KEYS}
    for appointment in (appointments or ()):
        key = bucket_of(getattr(appointment, "status", None))
        if key in counts:
            counts[key] += 1
    return counts


def in_bucket(status, bucket):
    """True if ``status`` belongs to the presentation ``bucket``."""
    return bool(bucket) and bucket_of(status) == bucket
