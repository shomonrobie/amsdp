"""announcement_delivery_entry_set_null

Revision ID: c9a2f4b8d1e7
Revises: b8e4c1a7d930
Create Date: 2026-12-01

O-MP33-7 (Product Owner decision, 2026-12-01) — an announcement delivery row
must survive the deletion of the queue entry it announced.

The problem
-----------
``queue_announcement_deliveries`` is the persistent answer to "was this call
actually announced?" (POD-4) and, by its own docstring, a row is never deleted:
it is the audit counterpart of the ``audit_events`` record written for the same
outcome.  Its ``queue_entry_id`` was declared ``NOT NULL`` with a plain foreign
key — NO ACTION — so the row's *preservation* depended on the entry it points
at *never* being deleted.  Deleting the entry failed with a foreign-key
violation instead of preserving the history, and any cleanup that removes queue
entries (``tests/amsdp_test_support.purge_org``, and any future retention work)
had to know about the announcement table to get past it.

The change
----------
Exactly two things, on one column, and nothing else:

``queue_entry_id`` becomes **nullable**
    the delivery no longer requires its entry to exist;
the foreign key's delete rule becomes **SET NULL**
    PostgreSQL clears the reference when the entry is deleted, instead of
    refusing the delete.  A delete rule cannot be amended in place, so the
    constraint is dropped and re-created.  Its **name is discovered** from
    ``pg_constraint`` — the constraint was created unnamed by ``a7c3f19d2b64``
    and PostgreSQL named it, so assuming a name here would be a guess.

Deliberately unchanged
----------------------
* ``organization_id`` stays ``NOT NULL``: it is the tenant key, and it is the
  reason a delivery outlives its entry without becoming unscoped.  It is *not*
  derived from the entry, so nothing about scope depends on the reference.
* ``call_event_id`` and its UNIQUE constraint stay exactly as they are.  That
  uniqueness is the cross-terminal claim (the first terminal to insert wins) and
  is the only locking scheme this table has.  It also carries the entry identity
  inside it — ``qce:<entry id>:<history index>`` (``queuing/events.py``) — so a
  NULL reference loses a *guarantee*, never the record's identity.
* ``idx_queue_announcement_entry`` is left alone.  A PostgreSQL B-tree index
  already omits rows whose key is NULL, so the index stays correct and small for
  the rows that can still use it; dropping it would remove a lookup the live
  rows depend on.
* No ``CASCADE`` anywhere: refusing is what the old constraint did, and *silently
  deleting the history* is the one outcome this decision exists to prevent.
* **No retention or deletion mechanism.**  Rows are still never deleted by the
  application or by this migration.  Automatic purging of announcement history
  needs a retention policy that does not exist yet (BR §39.8); this revision
  deliberately does not invent one, and no backfill writes a NULL.
* No row is rewritten, and no other table, column, constraint or index is
  touched.


The NULL reference is not a defect and not an error state: it means *the entry
was deleted after the announcement*, which is a fact the row should be able to
record.  The one behavioural consequence is documented where it lives — a
``requested`` delivery whose entry is gone cannot be resolved by a
doctor/assistant, because there is no doctor left to scope the request against;
the route answers the same non-disclosing **404** it answers for an entry the
caller may not see (``queuing/announcements.py``).

Forward-only and idempotent
---------------------------
Both steps are guarded by a read: the nullability from ``pg_attribute``
(``attnotnull``), the delete rule from ``pg_constraint`` (``confdeltype``, where
``'n'`` is SET NULL).  A second ``alembic upgrade head`` against a database that
already has the new shape is therefore a no-op, and so is an upgrade of a
database whose constraint is already SET NULL.

The downgrade refuses
---------------------
Restoring ``NOT NULL`` is only truthful while every row still has its entry.  If
any row has a NULL reference the downgrade **raises and changes nothing**:
inventing an entry id would be a lie, and deleting the rows would destroy the
history this decision exists to preserve.  Resolving those rows is a deliberate
act, not a migration side effect.

Not applied here
----------------
This revision has **not** been run against any database from the workstation
that authored it: no disposable PostgreSQL instance is reachable there and
``.clinerules`` §13.5 forbids pointing anything destructive at ``amsdp`` or
``amsdp_demo``.  It must be applied by the approved deployment process
(``alembic current`` first, ``_tools/pg_backup.sh`` before any upgrade), and the
Product Owner's approval covers *implementing* it, not applying it to the Ubuntu
host.

Status note, 2026-12-02 (appended; the paragraph above is kept as written, because
it records what was true when the revision was authored)
--------------------------------------------------------
The Product Owner **has since authorised and accepted** the application.  On
2026-12-02 this revision was applied to the Ubuntu-hosted ``amsdp`` database under
ten named safeguards: a verified backup, ``alembic current`` before and after
(``b8e4c1a7d930 -> c9a2f4b8d1e7``), a second ``upgrade`` proving idempotency, a
catalogue re-read (``attnotnull = false``, ``confdeltype = 'n'``, four indexes
unchanged, both sibling FKs still ``'a'``), a rolled-back behavioural probe, and
non-destructive smoke tests.  No downgrade was run.  The revision identities above
are unchanged; only this note was added, and no DDL in this file was touched.
Evidence: ``docs/deployment/AMSDP_O-MP33-7_Announcement_Delivery_Set_Null_Application_Record_V1.0.md``.
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = 'c9a2f4b8d1e7'
down_revision: Union[str, Sequence[str], None] = 'b8e4c1a7d930'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

TABLE = 'queue_announcement_deliveries'
COLUMN = 'queue_entry_id'
REFERENCED_TABLE = 'queue_entries'
REFERENCED_COLUMN = 'id'

#: What PostgreSQL calls the constraint when nobody named it.  Used only if the
#: catalogue says there is no foreign key at all, which would mean the database
#: was altered outside this chain.
FALLBACK_FK_NAME = 'queue_announcement_deliveries_queue_entry_id_fkey'

#: ``pg_constraint.confdeltype``: the delete rule of a foreign key.  ``'a'`` is
#: the default (NO ACTION) the original constraint carries; ``'n'`` is SET NULL.
NO_ACTION = 'a'
SET_NULL = 'n'
_CONFDELTYPE_NAMES = {'a': 'NO ACTION', 'r': 'RESTRICT', 'c': 'CASCADE',
                      'd': 'SET DEFAULT', 'n': 'SET NULL'}

#: The foreign key on ``queue_entry_id``, read from the catalogue rather than
#: assumed.  The table may carry several foreign keys and only this one's delete
#: rule is being changed, so the constraint's own column is matched through
#: ``conkey``.
_FK_QUERY = sa.text(
    "SELECT c.conname, c.confdeltype "
    "FROM pg_constraint AS c "
    "JOIN pg_attribute AS a "
    "  ON a.attrelid = c.conrelid AND a.attnum = ANY (c.conkey) "
    "WHERE c.contype = 'f' "
    "  AND c.conrelid = CAST(:table AS regclass) "
    "  AND a.attname = :column "
    "  AND NOT a.attisdropped "
    "ORDER BY c.conname")

#: ``pg_attribute.attnotnull`` — the column's nullability as stored, so the
#: upgrade and the downgrade both read the same fact from the same place.
_NOTNULL_QUERY = sa.text(
    "SELECT a.attnotnull "
    "FROM pg_attribute AS a "
    "WHERE a.attrelid = CAST(:table AS regclass) "
    "  AND a.attname = :column "
    "  AND NOT a.attisdropped")


def _is_postgres(connection) -> bool:
    """Whether the live connection can answer from the PostgreSQL catalogue."""
    return connection.dialect.name == 'postgresql'


def _column_is_not_null(connection) -> bool:
    """Whether ``queue_entry_id`` is still declared ``NOT NULL``."""
    if _is_postgres(connection):
        value = connection.execute(
            _NOTNULL_QUERY, {"table": TABLE, "column": COLUMN}).scalar()
        return bool(value)
    for column in sa.inspect(connection).get_columns(TABLE):
        if column['name'] == COLUMN:
            return not column['nullable']
    return False


def _foreign_key(connection):
    """``(name, confdeltype)`` for the foreign key on ``queue_entry_id``.

    ``(None, None)`` means the column carries no foreign key at all.  The name is
    discovered, never assumed: the constraint was created unnamed by
    ``a7c3f19d2b64`` and PostgreSQL generated its name.
    """
    if _is_postgres(connection):
        row = connection.execute(
            _FK_QUERY, {"table": TABLE, "column": COLUMN}).first()
        if row is None:
            return None, None
        return row[0], row[1]
    # Portable fallback (no PostgreSQL catalogue): the inspector reports the
    # delete rule as text.  Kept so the revision degrades honestly instead of
    # raising on a backend whose catalogue is unavailable.
    reverse = {name: rule for rule, name in _CONFDELTYPE_NAMES.items()}
    for fk in sa.inspect(connection).get_foreign_keys(TABLE):
        if fk.get('constrained_columns') == [COLUMN]:
            rule = (fk.get('options') or {}).get('ondelete') or 'NO ACTION'
            return fk.get('name'), reverse.get(str(rule).upper())
    return None, None


def _orphan_count(connection) -> int:
    """How many delivery rows have already lost their queue entry."""
    return connection.execute(sa.text(
        "SELECT count(*) FROM " + TABLE + " WHERE " + COLUMN + " IS NULL"
    )).scalar() or 0


def _refuse_if_orphans(connection) -> None:
    """Raise while any delivery row has lost its entry (approval condition 5).

    Called by :func:`downgrade` *before* it touches the schema, so a refusal
    leaves the database exactly as it was.  Kept as its own function because it
    is the one part of the downgrade that can be tested without running DDL.
    """
    orphans = _orphan_count(connection)
    if orphans:
        raise RuntimeError(
            f"refusing to downgrade O-MP33-7: {orphans} row(s) in {TABLE} have "
            f"a NULL {COLUMN}. {COLUMN} cannot be made NOT NULL without "
            "inventing an entry id, and taking those rows away would destroy "
            "the announcement history this revision exists to preserve. Resolve "
            "them deliberately (a reviewed decision), then downgrade.")

def upgrade() -> None:
    """Upgrade schema: nullable column, SET NULL delete rule."""
    connection = op.get_bind()
    inspector = sa.inspect(connection)
    if not inspector.has_table(TABLE):
        return

    if _column_is_not_null(connection):
        op.alter_column(TABLE, COLUMN, existing_type=sa.String(),
                        nullable=True)

    name, rule = _foreign_key(connection)
    if rule != SET_NULL:
        if name:
            # A delete rule cannot be altered in place; the constraint is
            # replaced, and only this column's constraint is touched.
            op.drop_constraint(name, TABLE, type_='foreignkey')
        op.create_foreign_key(name or FALLBACK_FK_NAME, TABLE, REFERENCED_TABLE,
                              [COLUMN], [REFERENCED_COLUMN],
                              ondelete='SET NULL')


def downgrade() -> None:
    """Downgrade schema: NO ACTION delete rule, NOT NULL column.

    Refuses while any delivery row has lost its entry — see the module docstring.
    A downgrade that deleted those rows would destroy the record the decision
    preserves, and one that back-filled an entry id would invent one.
    """
    connection = op.get_bind()
    inspector = sa.inspect(connection)
    if not inspector.has_table(TABLE):
        return

    _refuse_if_orphans(connection)

    name, rule = _foreign_key(connection)
    if name and rule != NO_ACTION:
        op.drop_constraint(name, TABLE, type_='foreignkey')
        op.create_foreign_key(name, TABLE, REFERENCED_TABLE,
                              [COLUMN], [REFERENCED_COLUMN])

    if not _column_is_not_null(connection):
        op.alter_column(TABLE, COLUMN, existing_type=sa.String(),
                        nullable=False)

