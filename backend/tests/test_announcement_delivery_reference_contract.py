"""O-MP33-7 — an announcement delivery outlives its queue entry: the contract.

What this module proves, and what it does not
---------------------------------------------
These are **source and schema** tests. They assert the properties the Product
Owner approved on 2026-12-01 and that the code, the model and the migration are
written to hold — with no session, no server and no database:

* ``queue_announcement_deliveries.queue_entry_id`` is nullable and its foreign
  key is ``ON DELETE SET NULL`` — never ``CASCADE``, which would delete the very
  history the decision preserves;
* ``organization_id`` stayed ``NOT NULL`` and ``call_event_id`` stayed
  ``NOT NULL`` **and unique** — the tenant key and the cross-terminal claim;
* the migration declares the head it was written against, discovers the foreign
  key's name from ``pg_constraint`` instead of guessing it, touches no index and
  deletes nothing;
* the downgrade refuses while a NULL reference exists;
* no module gained a retention or deletion path, and ``purge_org`` still knows
  nothing about announcements — the reference lives in the schema, not in a
  cleanup helper;
* the readers tolerate a NULL reference, and the doctor/assistant refusal is
  still the non-disclosing **404**.

They deliberately do **not** claim the delete rule works. That is
``test_announcement_delivery_set_null.py``: it needs PostgreSQL, deletes a real
queue entry and reads the surviving row. A green run here means *the contract is
written*, not *the behaviour is verified* — the implementation report says the
same thing in the same words.
"""

import ast
import importlib.util
import re
from pathlib import Path

import pytest

BACKEND = Path(__file__).resolve().parent.parent
VERSIONS = BACKEND / "alembic" / "versions"
MIGRATION_PATH = VERSIONS / "c9a2f4b8d1e7_announcement_delivery_entry_set_null.py"
ANNOUNCEMENTS = BACKEND / "queuing" / "announcements.py"
SUPPORT = Path(__file__).resolve().with_name("amsdp_test_support.py")
MODELS = BACKEND / "common" / "models.py"

TABLE = "queue_announcement_deliveries"
COLUMN = "queue_entry_id"


def _source(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def _load(path: Path):
    """Import a migration module without a database: it only defines metadata."""
    spec = importlib.util.spec_from_file_location(f"_mig_{path.stem}", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="module")
def migration():
    return _load(MIGRATION_PATH)


@pytest.fixture(scope="module")
def delivery_table():
    from common.models import QueueAnnouncementDelivery
    return QueueAnnouncementDelivery.__table__


# ---------------------------------------------------------------------------
# The schema decision itself
# ---------------------------------------------------------------------------

def test_the_reference_is_nullable(delivery_table):
    """A delivery may no longer require its entry to exist (O-MP33-7)."""
    assert delivery_table.c[COLUMN].nullable is True


def test_the_delete_rule_is_set_null_and_never_cascade(delivery_table):
    """The row is preserved when the entry goes; it is never taken with it."""
    keys = [fk for fk in delivery_table.c[COLUMN].foreign_keys]
    assert len(keys) == 1, "queue_entry_id must carry exactly one foreign key"
    assert keys[0].target_fullname == "queue_entries.id"
    assert keys[0].ondelete == "SET NULL"


def test_no_foreign_key_on_the_table_cascades(delivery_table):
    """No CASCADE anywhere: a delete must never erase announcement history."""
    for column in delivery_table.columns:
        for foreign_key in column.foreign_keys:
            assert (foreign_key.ondelete or "").upper() != "CASCADE", column.name


def test_the_tenant_key_stayed_not_null(delivery_table):
    """``organization_id`` is why a surviving row is never unscoped."""
    assert delivery_table.c.organization_id.nullable is False


def test_the_claim_identity_is_unchanged(delivery_table):
    """``call_event_id`` keeps NOT NULL *and* UNIQUE — the claim mechanism."""
    assert delivery_table.c.call_event_id.nullable is False
    uniques = [c for c in delivery_table.constraints
               if c.__class__.__name__ == "UniqueConstraint"]
    assert [(col.name) for c in uniques for col in c.columns] == ["call_event_id"]


def test_the_indexes_are_untouched(delivery_table):
    """The B-tree already omits NULL keys; dropping it would lose a lookup."""
    indexes = {index.name: [col.name for col in index.columns]
               for index in delivery_table.indexes}
    assert indexes.get("idx_queue_announcement_entry") == [COLUMN]
    assert indexes.get("idx_queue_announcement_org_time") == ["organization_id",
                                                             "requested_at"]


# ---------------------------------------------------------------------------
# The migration: chained, guarded, discoverable, and refusing where it must
# ---------------------------------------------------------------------------

def test_the_migration_is_chained_to_the_head_it_was_written_against(migration):
    assert migration.revision == "c9a2f4b8d1e7"
    assert migration.down_revision == "b8e4c1a7d930"
    assert (migration.TABLE, migration.COLUMN) == (TABLE, COLUMN)


#: The head set the repository is expected to carry. One head today: VS-13's
#: ``a7c4f1e93b58`` (payments and refunds) is chained onto VS-12's
#: ``f4b2d8e6a1c9`` (account verification challenges), which is chained onto
#: VS-11's ``d7c1e9f4a2b6`` (platform support grants), which is chained onto
#: VS-10's ``e9b4c2f7a1d3`` -> VS-08's ``c6f2a9d4e7b1`` ->
#: ``d5b9e3f1a742`` -> ``c4e7a1b93f28`` -> ``b7f3c1a90d24`` ->
#: ``d1a4c7e92b38`` -> ``c9a2f4b8d1e7``, so this module's own revision stopped
#: being the head on 2026-12-04 and an assertion pinned to
#: it could never pass again. The pin stays strict — an unexpected extra head, a
#: missing head or a re-pointed ``down_revision`` all fail. Moving it is a
#: one-line act; merging or re-basing the chain is a migration decision (D-2),
#: never a side effect of a test change.
EXPECTED_HEADS = {"a7c4f1e93b58"}


def test_the_chain_has_exactly_one_head():
    """Two heads make ``alembic upgrade head`` refuse — the a7c3f19d2b64 lesson.

    The expected value is the repository's *current* head set, not this module's
    own revision. Pinning ``c9a2f4b8d1e7`` made the assertion unsatisfiable the
    moment ``d1a4c7e92b38`` was chained onto it, and no product change could fix
    it — the red it produced said nothing about the migration it guarded.
    """
    modules = [_load(path) for path in sorted(VERSIONS.glob("*.py"))]
    revisions = {module.revision for module in modules}
    parents = set()
    for module in modules:
        down = module.down_revision
        if isinstance(down, (tuple, list)):
            parents.update(down)
        elif down:
            parents.add(down)
    heads = revisions - parents
    assert heads == EXPECTED_HEADS, (
        f"expected heads {sorted(EXPECTED_HEADS)}, found {sorted(heads)}; "
        "move EXPECTED_HEADS in the commit that moves the head")
    # A head set alone cannot see a hole in the middle of the chain: delete a
    # middle revision and the survivor is still the only head, while
    # ``alembic upgrade head`` cannot reach it. A dangling parent is the tell.
    assert parents <= revisions, (
        "down_revision names a revision with no file: "
        f"{sorted(parents - revisions)}")


def test_the_foreign_key_name_is_discovered_not_assumed():
    """The constraint was created unnamed; only the catalogue knows its name."""
    source = _source(MIGRATION_PATH)
    assert "pg_constraint" in source and "confdeltype" in source
    assert "conname" in source
    assert "a7c3f19d2b64" in source     # names the revision that left it unnamed


def test_the_upgrade_is_guarded_and_forward_only():
    source = _source(MIGRATION_PATH)
    assert "inspector.has_table" in source
    assert "_column_is_not_null" in source      # nullability read, not assumed
    assert "_foreign_key(" in source            # delete rule read, not assumed
    assert "SET_NULL" in source
    assert "op.alter_column" in source
    assert "op.create_foreign_key" in source and "ondelete='SET NULL'" in source
    # A delete rule cannot be amended in place, so it is replaced — but no table
    # and no index is dropped, and no row is written.
    assert "op.drop_table" not in source
    assert "op.drop_index" not in source
    assert "op.execute" not in source, "the migration must write no data"
    assert "TRUNCATE" not in source.upper()


def test_no_retention_or_deletion_path_was_added():
    """Approval condition 6: no automatic retention, no purge of history.

    Checked against the *code*: the SQL the revision could run (string literals)
    and the functions it calls — not the prose, which necessarily discusses
    delete rules.
    """
    source = _source(MIGRATION_PATH)
    tree = ast.parse(source)
    literals = "\n".join(node.value for node in ast.walk(tree)
                         if isinstance(node, ast.Constant)
                         and isinstance(node.value, str)).upper()
    for statement in ("DELETE FROM", "TRUNCATE", "DROP TABLE", "RETENTION_DAYS"):
        assert statement not in literals, (
            f"the migration must not run {statement!r}")
    called = {node.func.attr for node in ast.walk(tree)
              if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)}
    assert not called & {"delete", "truncate", "purge", "drop_all"}, sorted(called)
    assert "op.execute" not in source, "the migration must write no data"


def test_the_downgrade_refuses_before_it_changes_anything():
    """Approval condition 5: a NULL reference blocks the downgrade."""
    source = _source(MIGRATION_PATH)
    tree = ast.parse(source)
    downgrade = next(node for node in tree.body
                     if isinstance(node, ast.FunctionDef)
                     and node.name == "downgrade")
    body = ast.get_source_segment(source, downgrade)
    assert "_refuse_if_orphans" in body, (
        "the downgrade must refuse while a NULL queue_entry_id exists")
    assert body.index("_refuse_if_orphans") < body.index("alter_column"), (
        "the refusal must happen before any schema change")


# ---------------------------------------------------------------------------
# The readers: a missing entry must be survivable, and the refusal unchanged
# ---------------------------------------------------------------------------

def test_the_delivery_view_reports_a_missing_entry_as_null():
    source = _source(ANNOUNCEMENTS)
    assert '"queue_entry_id": delivery.queue_entry_id,' in source
    assert 'delivery.queue_entry_id or ""' not in source, (
        "an empty string would spell 'no entry' and 'no id' the same way")


def test_the_doctor_and_assistant_scope_check_handles_a_missing_entry():
    source = _source(ANNOUNCEMENTS)
    assert "if delivery.queue_entry_id:" in source
    assert source.count('"announcement delivery not found"') >= 3, (
        "the non-disclosing 404 must stay the only answer for an unseen or "
        "unresolvable delivery")


def test_no_module_deletes_delivery_rows():
    """Rows are never deleted by the application — not before, not now."""
    pattern = re.compile(r"QueueAnnouncementDelivery\)[^\n]*\.delete\(")
    skip = ("alembic", "tests", ".venv", "site-packages", "__pycache__")
    offenders = [path.name for path in BACKEND.rglob("*.py")
                 if not any(part in skip for part in path.parts)
                 and pattern.search(_source(path))]
    assert offenders == [], f"delivery rows deleted in {offenders}"


def test_the_purge_helper_still_knows_nothing_about_announcements():
    """The fix belongs in the foreign key, not in a cleanup told about it.

    If ``purge_org`` had to delete deliveries to survive, the history would be
    going with the entry — which is the outcome O-MP33-7 exists to prevent.
    """
    assert "QueueAnnouncementDelivery" not in _source(SUPPORT)


def test_the_retention_reference_points_at_the_business_rules():
    """Approval condition 7: the non-existent W2 §5.3 citation is corrected."""
    source = _source(MODELS)
    assert "W2 reliability report, section 5.3" not in source
    assert "§39.8" in source
