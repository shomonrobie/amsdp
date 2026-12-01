"""The purge contract every database-backed module inherits — O-MP33-6.

``tests/amsdp_test_support.purge_org`` is the only cleanup the PostgreSQL suite
shares.  A row it forgets is not a tidiness problem: since PO-RBAC-01 a
``staff_doctor_assignments`` row *is* the effective doctor scope of a staff
user, so a forgotten assignment hands the next test an authority it never asked
for.  The helper carried exactly that gap — it deleted
``staff_capability_grants``, ``doctor_branches``, queue, appointment, schedule
and patient rows, and never an assignment.

The gap is closed in the helper.  What this module adds is the part that does
not decay: the contract is asserted against ``purge_org``'s own syntax tree, so
the next person who adds an authority table, or who deletes a reference row to
"tidy up", fails a test instead of quietly changing what every other module
means by a clean database.

Four properties, all of them properties of the source and none of the runtime:

* both authority tables are purged (``staff_capability_grants`` **and**
  ``staff_doctor_assignments``);
* the assignment delete is filtered on ``organization_id`` — a purge may never
  reach another tenant;
* no ``delete()`` in the helper is unfiltered;
* the reference rows the docstring promises to keep — organization, branch,
  doctor, staff user — and the append-only ``audit_events`` trail are never
  deleted.

No database and no server: this module answers identically with and without
PostgreSQL, which is why it can run on the development workstation where the
database-backed modules cannot.  The behavioural half — that the row really is
gone from PostgreSQL afterwards — is ``tests/test_purge_org_assignments.py``,
which needs a database and therefore runs on CI.
"""

import ast
import os
from pathlib import Path

import pytest

SUPPORT_PATH = Path(__file__).resolve().with_name("amsdp_test_support.py")

#: The two tables that carry authority in this suite.  Both must be purged.
AUTHORITY_MODELS = ("StaffCapabilityGrant", "StaffDoctorAssignment")

#: Rows the helper's docstring promises to keep: reference data referenced by the
#: append-only audit trail.  ``AuditEvent`` is here for a stronger reason —
#: ``.clinerules`` §3 forbids rewriting the trail at all.
KEPT_MODELS = ("Organization", "Branch", "Doctor", "StaffUser", "AuditEvent")


def _purge_ast() -> ast.FunctionDef:
    """The ``purge_org`` function, parsed from the helper's source."""
    tree = ast.parse(SUPPORT_PATH.read_text(encoding="utf-8"))
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name == "purge_org":
            return node
    raise AssertionError(
        f"purge_org is no longer defined at module level in {SUPPORT_PATH.name}")


def _chain(node) -> list:
    """Dotted names under a call: ``s.query(X).filter(...).delete()`` → a list."""
    names, current = [], node
    while True:
        if isinstance(current, ast.Call):
            current = current.func
        elif isinstance(current, ast.Attribute):
            names.append(current.attr)
            current = current.value
        elif isinstance(current, ast.Name):
            names.append(current.id)
            return names
        else:
            return names


def _calls(function: ast.FunctionDef, method: str) -> list:
    """Every ``<something>.<method>(...)`` call inside *function*."""
    return [node for node in ast.walk(function)
            if isinstance(node, ast.Call)
            and isinstance(node.func, ast.Attribute)
            and node.func.attr == method]


def _queried_models(function: ast.FunctionDef) -> set:
    """Model names the helper asks the session for."""
    models = set()
    for call in _calls(function, "query"):
        if call.args and isinstance(call.args[0], ast.Name):
            models.add(call.args[0].id)
    return models


def _delete_target(call) -> str | None:
    """The model a ``s.query(X).filter(...).delete()`` call actually deletes.

    The model name is an *argument* of the innermost ``query()`` call, not part
    of the dotted chain, so it has to be read from there.
    """
    for node in ast.walk(call):
        if (isinstance(node, ast.Call)
                and isinstance(node.func, ast.Attribute)
                and node.func.attr == "query"
                and node.args and isinstance(node.args[0], ast.Name)):
            return node.args[0].id
    return None


@pytest.fixture(scope="module")
def purge_org_ast() -> ast.FunctionDef:
    return _purge_ast()


@pytest.mark.parametrize("model", AUTHORITY_MODELS)
def test_the_purge_deletes_every_authority_table(purge_org_ast, model):
    """A capability grant and a doctor assignment are both cleaned up.

    The assignment half is O-MP33-6: it was the missing one, and pinning it here
    means removing the delete fails loudly instead of quietly returning the
    suite to inherited scopes.
    """
    assert model in _queried_models(purge_org_ast), (
        f"purge_org never deletes {model} rows: an authority row left behind "
        "widens the next test's scope")


@pytest.mark.parametrize("model", KEPT_MODELS)
def test_the_purge_never_deletes_a_reference_row(purge_org_ast, model):
    """Reference data and the audit trail survive a purge."""
    assert model not in _queried_models(purge_org_ast), (
        f"purge_org touches {model}: reference rows are reused, and the audit "
        "trail is append-only")


def test_the_assignment_delete_is_scoped_to_one_organization(purge_org_ast):
    """The assignment delete names ``organization_id``, so it cannot cross tenants."""
    source = SUPPORT_PATH.read_text(encoding="utf-8")
    deletes = [call for call in _calls(purge_org_ast, "delete")
               if _delete_target(call) == "StaffDoctorAssignment"]
    assert len(deletes) == 1, "expected exactly one assignment delete"
    segment = ast.get_source_segment(source, deletes[0]) or ""
    assert "StaffDoctorAssignment.organization_id" in segment, (
        "the assignment delete must be filtered by organization_id; got: "
        + segment)


def test_no_delete_in_the_purge_is_unfiltered(purge_org_ast):
    """Every ``delete()`` in the helper carries a filter.

    A ``session.query(Model).delete()`` with no predicate would empty a table the
    caller's organization does not own — the worst possible outcome for a
    cleanup helper, and invisible until another tenant's data disappears.
    """
    unfiltered = [call for call in _calls(purge_org_ast, "delete")
                  if "filter" not in _chain(call)]
    assert not unfiltered, f"{len(unfiltered)} unfiltered delete(s) in purge_org"


def test_the_guard_reads_the_helper_it_claims_to_guard():
    """Negative control: the subject really is the suite's shared helper.

    Without this, a renamed or moved helper would make every assertion above
    vacuously true about an unrelated file — the failure mode a source-level
    guard is most likely to have.
    """
    source = SUPPORT_PATH.read_text(encoding="utf-8")
    assert os.path.basename(SUPPORT_PATH) == "amsdp_test_support.py"
    assert "def purge_org(" in source
    assert "synchronize_session=False" in source
