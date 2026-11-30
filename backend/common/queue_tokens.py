"""Single authority for AMSDP daily queue token allocation.

BR §24–§31: a queue token identifies one patient for one doctor on one day, so
the token must be issued exactly once.  Every service that enqueues a patient
must allocate through :func:`allocate_daily_token` -- never through ``count(*)``
of its own table -- otherwise two counters drift apart and two live entries end
up sharing a token.

Finding SEQ4-TOKEN-P1 (Sequence 4 acceptance run): the appointment service's
``POST /api/v1/appointments/{id}/check-in`` allocated ``count(*) + 1`` over
``queue_entries`` while the queuing service used the atomic
``queue_sequences`` row.  A walk-in enqueued after a scheduled check-in was
therefore issued ``T-<DOC>-001`` a second time (two *active* entries with the
same token for the same doctor and day), which is a patient-identification
hazard on the DQD screen and on printed slips.

MP-11 / W3.4 — configurable numbering (finding F-W1-01)
------------------------------------------------------
:func:`token_for` derives its prefix from ``doctor_id[:6]``, which was fine while
doctor ids were distinct in their first six characters.  They are not always: the
synthetic dataset's ids are ``scn-dr-111``…``scn-dr-314``, so **every** doctor
shares the prefix ``SCN-DR`` and fourteen different doctors issue ``T-SCN-DR-001``
on the same day.  Per-(doctor, day) uniqueness — the product's actual guarantee —
still holds, but two printed slips can read identically.

The fix is deliberately *additive*, because a token that has been issued cannot be
rewritten (BR §31: configuration applies to future allocations only):

* :func:`token_for` keeps its exact behaviour when no prefix is supplied, so every
  token already printed, displayed or stored still resolves to the same patient;
* a caller may pass an explicit ``prefix``/``serial_width`` from facility
  configuration, and :func:`resolve_numbering` validates it instead of trusting it;
* :func:`prefix_collisions` reports doctors that would collide, which is what a
  settings screen or an operator check needs before choosing a prefix;
* :func:`duplicate_tokens` is the **pre-check** MP-11 requires before anyone adds
  a UNIQUE constraint to ``queue_entries.token`` (finding F-W1-03).  The
  constraint itself is not added here: it needs a PostgreSQL migration and a
  duplicate-free backfill, both recorded as unproven in the MP-11 design.

What is deliberately **not** implemented is stated in the same design document:
*continuous* numbering needs a per-doctor serial that outlives the day (a new
counter, therefore a migration), and *room* scope is deferred by DQD-002 / D-08.
:func:`resolve_numbering` accepts those values as *known* and
:func:`allocate_daily_token` refuses them with a named error rather than silently
allocating a daily, doctor-scoped token and calling it something else.
"""
from sqlalchemy import text

#: Numbering modes BR §31/§52 defines.  ``daily`` is what the product ships.
NUMBERING_MODES = ("daily", "continuous")

#: Numbering scopes.  ``room`` is deferred (DQD-002 / D-08), not unknown.
NUMBERING_SCOPES = ("doctor", "room")

#: The defaults that reproduce today's behaviour exactly.
TOKEN_NUMBERING_DEFAULTS = {
    "mode": "daily",
    "scope": "doctor",
    #: Organization-wide prefix; ``None`` means "derive from the doctor id".
    "prefix": None,
    #: Per-doctor overrides — the only place a collision can actually be fixed,
    #: because an organization-wide prefix is shared by every doctor in it.
    "doctor_prefixes": {},
    "serial_width": 3,
}

#: Longest permitted configured prefix.  A token is ``T-<prefix>-<serial>`` and has
#: to stay readable on a slip and on a board across a waiting hall.
MAX_PREFIX_LENGTH = 8
MIN_SERIAL_WIDTH, MAX_SERIAL_WIDTH = 1, 6


class NumberingError(ValueError):
    """A numbering configuration, or a requested mode, cannot be honoured."""


def prefix_for(doctor_id: str, prefix: str = None) -> str:
    """The prefix a doctor's tokens carry — configured value, else the default."""
    if prefix:
        return prefix.strip().upper()
    return doctor_id[:6].upper()


def token_for(doctor_id: str, serial: int, prefix: str = None,
              serial_width: int = 3) -> str:
    """The display token for an already reserved daily serial.

    With no ``prefix``/``serial_width`` this is byte-identical to the original
    implementation, which is what keeps every issued token valid.
    """
    return (f"T-{prefix_for(doctor_id, prefix)}-"
            f"{int(serial):0{int(serial_width)}d}")


def prefix_collisions(doctor_ids, settings=None):
    """``{prefix: [doctor ids]}`` for every prefix more than one doctor would use.

    This is finding **F-W1-01** made visible.  Pass *settings* to check a proposed
    configuration before it is saved — which is what a settings screen should do,
    because saving a prefix map that still collides would recreate the defect it
    exists to remove.
    """
    settings = resolve_numbering(settings)
    groups = {}
    for doctor_id in doctor_ids:
        groups.setdefault(numbering_prefix(settings, doctor_id),
                          []).append(doctor_id)
    return {prefix: sorted(ids) for prefix, ids in groups.items()
            if len(ids) > 1}


def _clean_prefix(value, field="prefix"):
    """Validate one configured prefix and return it upper-cased."""
    if not isinstance(value, str):
        raise NumberingError(f"{field} must be a string")
    cleaned = value.strip().upper()
    if not cleaned:
        raise NumberingError(f"{field} must not be blank")
    if len(cleaned) > MAX_PREFIX_LENGTH:
        raise NumberingError(
            f"{field} must be at most {MAX_PREFIX_LENGTH} characters")
    if not all(character.isalnum() or character == "-" for character in cleaned):
        raise NumberingError(f"{field} may contain only letters, digits and -")
    return cleaned


def resolve_numbering(config=None):
    """Validate a stored numbering configuration; return the effective settings.

    ``config`` is a mapping (typically ``organizations.config["token_numbering"]``)
    and may be ``None``, partial, or wrong.  Anything unusable raises
    :class:`NumberingError` naming the field — a facility's token numbering must
    never silently fall back to something else, because the fallback would be
    indistinguishable from the setting having worked.
    """
    resolved = dict(TOKEN_NUMBERING_DEFAULTS)
    if config is None:
        return resolved
    if not isinstance(config, dict):
        raise NumberingError("token numbering configuration must be a mapping")

    unknown = set(config) - set(TOKEN_NUMBERING_DEFAULTS)
    if unknown:
        raise NumberingError(
            "unknown token numbering field(s): " + ", ".join(sorted(unknown)))

    mode = config.get("mode", resolved["mode"])
    if mode not in NUMBERING_MODES:
        raise NumberingError(
            f"mode must be one of {', '.join(NUMBERING_MODES)} (got {mode!r})")
    scope = config.get("scope", resolved["scope"])
    if scope not in NUMBERING_SCOPES:
        raise NumberingError(
            f"scope must be one of {', '.join(NUMBERING_SCOPES)} (got {scope!r})")

    prefix = config.get("prefix", resolved["prefix"])
    if prefix is not None:
        prefix = _clean_prefix(prefix)

    overrides = config.get("doctor_prefixes", resolved["doctor_prefixes"])
    if overrides is None:
        overrides = {}
    if not isinstance(overrides, dict):
        raise NumberingError("doctor_prefixes must be a mapping of doctor id to "
                             "prefix")
    cleaned_overrides = {}
    for doctor_id, value in overrides.items():
        if not isinstance(doctor_id, str) or not doctor_id.strip():
            raise NumberingError("doctor_prefixes keys must be non-empty doctor ids")
        cleaned_overrides[doctor_id.strip()] = _clean_prefix(
            value, f"doctor_prefixes[{doctor_id}]")
    if len(set(cleaned_overrides.values())) != len(cleaned_overrides):
        raise NumberingError(
            "doctor_prefixes gives the same prefix to more than one doctor, which "
            "would recreate the collision it exists to remove")

    width = config.get("serial_width", resolved["serial_width"])
    try:
        width = int(width)
    except (TypeError, ValueError):
        raise NumberingError("serial_width must be an integer")
    if not MIN_SERIAL_WIDTH <= width <= MAX_SERIAL_WIDTH:
        raise NumberingError(
            f"serial_width must be between {MIN_SERIAL_WIDTH} and {MAX_SERIAL_WIDTH}")

    return {"mode": mode, "scope": scope, "prefix": prefix,
            "doctor_prefixes": cleaned_overrides, "serial_width": width}


def numbering_prefix(settings, doctor_id: str) -> str:
    """The effective prefix for *doctor_id* under already-resolved *settings*.

    Precedence: the doctor's own override, then the organization-wide prefix, then
    the historic derivation (``doctor_id[:6]``).  The order matters: an
    organization-wide prefix is shared by every doctor in the organization, so it
    cannot by itself remove a collision — only a per-doctor override can.
    """
    settings = resolve_numbering(settings)
    override = (settings["doctor_prefixes"] or {}).get(doctor_id)
    return prefix_for(doctor_id, override or settings["prefix"])


def allocate_daily_token(session, doctor_id: str, day, *, numbering=None):
    """Atomically reserve the next daily serial for ``doctor_id`` on ``day``.

    Returns ``(serial, token)``.  The ``INSERT ... ON CONFLICT`` keeps the
    counter atomic under concurrent check-ins, and the row belongs to the
    caller's transaction, so a rolled-back enqueue does not burn a serial.

    ``numbering`` is an already-validated configuration
    (:func:`resolve_numbering`) or ``None`` for today's behaviour.  **The
    allocation itself is unchanged**: this function remains the only authority for
    a token number, the serial still comes from ``queue_sequences``, and no
    ``COUNT(*)`` is involved anywhere.
    """
    settings = resolve_numbering(numbering)
    if settings["mode"] != "daily":
        raise NumberingError(
            "continuous numbering is not implemented: it needs a per-doctor serial "
            "that outlives the day (a new counter, therefore an MP-11 migration). "
            "The daily allocator will not silently issue a daily token instead.")
    if settings["scope"] != "doctor":
        raise NumberingError(
            "room-scoped numbering is deferred (DQD-002 / D-08): the queue model "
            "carries no room, so a room-scoped serial cannot be allocated.")

    row = session.execute(
        text(
            "INSERT INTO queue_sequences (doctor_id, date, last_value) "
            "VALUES (:d, :dt, 1) "
            "ON CONFLICT (doctor_id, date) "
            "DO UPDATE SET last_value = queue_sequences.last_value + 1 "
            "RETURNING last_value"
        ),
        {"d": doctor_id, "dt": day},
    ).fetchone()
    serial = row[0]
    return serial, token_for(doctor_id, serial,
                             numbering_prefix(settings, doctor_id),
                             settings["serial_width"])


def duplicate_tokens(session):
    """Every ``(doctor, date, token)`` held by more than one queue entry.

    Finding **F-W1-03**: ``queue_entries.token`` carries no UNIQUE constraint, so
    the guarantee is the atomic counter plus application discipline.  This is the
    *pre-check* MP-11 demands before such a constraint is added: an empty result is
    the evidence that no backfill is needed, a non-empty one names the rows to
    resolve first.  Read-only.
    """
    rows = session.execute(text(
        "SELECT doctor_id, date, token, COUNT(*) AS total "
        "FROM queue_entries WHERE token IS NOT NULL "
        "GROUP BY doctor_id, date, token HAVING COUNT(*) > 1 "
        "ORDER BY doctor_id, date, token"
    )).fetchall()
    return [{"doctor_id": row[0], "date": row[1], "token": row[2],
             "count": row[3]} for row in rows]
