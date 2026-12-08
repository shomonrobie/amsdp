"""O-P3A6-22 — a booking lands in the branch whose slot was on screen.

The live finding: a slot displayed in one branch was written into another.  Three
independent fallbacks, each defensible alone, produced it.

* the availability grid merged every schedule the caller could read, so a time one
  branch publishes appeared on another branch's screen;
* the doctor directory fell back to *all* doctors when the branch filter came back
  empty;
* ``_resolve_location`` preferred a schedule in a branch, then fell through to
  **any** reachable branch of the organisation, and the route resolved the branch
  from ``auth.branch_id`` rather than from the slot that was clicked.

The screen half is guarded by ``frontend/tests/appointment-branch-scope.test.mjs``.
This module guards the server half, against ``appointment/main.py``'s own syntax
tree:

* ``AppointmentCreate`` carries the branch the operator was looking at;
* the route reads it from the **request**, checks ``_may_book_branch``, and answers
  a foreign branch with a non-disclosing ``404`` — never ``403``, which would
  confirm the branch exists;
* the cross-branch schedule fallback in ``_resolve_location`` is gated on
  ``not strict_branch``, and a strictly-scoped resolution that finds nothing
  answers ``422 doctor_not_at_branch`` rather than borrowing another branch;
* the resolution never reads ``auth.branch_id``: the location comes from the
  argument, so neither the body nor the token can silently redirect it.

No database and no server: this module answers identically with and without
PostgreSQL, so it runs on the development workstation where the database-backed
modules cannot (``.clinerules`` §13.5).  The behavioural half — that the rows
really land in the branch, and that a foreign branch answers 404 — needs the
dedicated test database and is not claimed here.
"""

import ast
from pathlib import Path

MAIN_PATH = Path(__file__).resolve().parents[1] / "appointment" / "main.py"

REPO_ROOT = Path(__file__).resolve().parents[2]
BOOKING_PAGE = REPO_ROOT / "frontend" / "pages" / "appointments.js"


def _module():
    """The parsed module, read once per test (cheap, and never cached stale)."""
    return ast.parse(MAIN_PATH.read_text(encoding="utf-8"))


def _function(tree, name):
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name == name:
            return node
    raise AssertionError(f"{name} is no longer defined at module level in {MAIN_PATH.name}")


def _source(node):
    return ast.get_source_segment(MAIN_PATH.read_text(encoding="utf-8"), node) or ""


def _route(tree):
    """The booking route: the function that takes ``AppointmentCreate``."""
    for node in tree.body:
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        for arg in node.args.args:
            annotation = arg.annotation
            if isinstance(annotation, ast.Name) and annotation.id == "AppointmentCreate":
                return node
    raise AssertionError("no route takes an AppointmentCreate payload")


def test_the_contract_carries_the_branch_the_operator_was_looking_at():
    tree = _module()
    model = None
    for node in tree.body:
        if isinstance(node, ast.ClassDef) and node.name == "AppointmentCreate":
            model = node
    assert model is not None, "AppointmentCreate is gone"
    fields = {node.target.id: node
              for node in model.body if isinstance(node, ast.AnnAssign)}
    assert "branch_id" in fields, (
        "the booking contract must accept the branch whose slot was clicked; "
        "without it the server has to guess, which is the defect")
    # Optional with a None default: older clients send nothing and a branch-scoped
    # caller's branch still comes from the token.
    annotation = ast.get_source_segment(MAIN_PATH.read_text(encoding="utf-8"),
                                        fields["branch_id"].annotation)
    assert annotation.startswith("Optional["), annotation
    default = fields["branch_id"].value
    assert isinstance(default, ast.Constant) and default.value is None


def test_a_branch_the_token_may_not_book_into_fails_closed_as_not_found():
    route = _source(_route(_module()))
    assert 'requested_branch = (data.branch_id or "").strip() or None' in route, (
        "the branch must be read from the request body, trimmed, and empty means "
        "'the caller did not say'")
    assert "if requested_branch is not None and not _may_book_branch(auth, requested_branch):" in route
    assert 'raise HTTPException(404, "branch not found")' in route, (
        "a foreign branch is 404 — 403 would confirm the branch exists (§3)")
    assert "403" not in route.split("requested_branch = ")[1].split("booking_target = ")[0], (
        "the branch check must never answer 403")


def test_a_named_branch_must_belong_to_the_callers_tenant_first():
    """Tenant membership is asked before bookability, and answered the same way.

    ``branch_accessible`` short-circuits to True for an ``org_admin`` without
    consulting the tenant, so order matters: a foreign branch must never reach
    resolution and be refused as "no schedule here" (O-DRW03-2).
    """
    route = _source(_route(_module()))
    assert "branch_in_organization(" in route, (
        "a named branch must be checked against auth.organization_id")
    assert route.index("branch_in_organization(") < route.index("_may_book_branch(")
    assert 'raise HTTPException(404, "branch not found")' in route, (
        "both refusals are the same non-disclosing 404")


def test_naming_the_branch_makes_the_resolution_strict():
    route = _source(_route(_module()))
    assert "booking_target = requested_branch or auth.branch_id" in route, (
        "the token's branch is the fallback only when the operator named none — "
        "never a replacement for the one they did name")
    assert "strict_branch=bool(requested_branch)" in route, (
        "strictness follows what the caller *named*, not what the token carries: "
        "the Q4 cross-branch grant exists so a branch-scoped receptionist can book "
        "into a branch she did not name, and an older client that sends nothing must "
        "not start failing")
    assert "strict_branch=bool(booking_target)" not in route, (
        "making every token branch strict would delete the Q4 path")


def test_the_cross_branch_fallback_is_gated_not_removed_blindly():
    resolve = _source(_function(_module(), "_resolve_location"))
    assert "if schedule is None and not strict_branch:" in resolve, (
        "the org-wide fallback must exist only for a caller that named no branch")
    # Every schedule fallback loop sits inside the guard: the second `for` in the
    # function is the guarded one, so at most one unguarded loop may precede it.
    guarded = resolve.split("if schedule is None and not strict_branch:")[1]
    tail = guarded.split("query = session.query(ScheduleSession)")[0]
    assert "for row in schedule_rows" in tail, (
        "the guarded fallback is the one that consults other branches")


def test_an_empty_branch_answers_doctor_not_at_branch_instead_of_guessing():
    resolve = _source(_function(_module(), "_resolve_location"))
    assert "if strict_branch and schedule is None and clinic is None:" in resolve
    refusal = resolve.split("doctor_not_at_branch:")[0].rsplit("HTTPException(", 1)[1]
    assert "422" in refusal, (
        "422, not 404: the branch and the doctor both exist — what is missing is a "
        "published schedule there, and the words say so")
    assert "pick another doctor or branch" in resolve


def test_the_resolution_never_reads_the_branch_from_the_token():
    """The location comes from the argument, not from ``auth``.

    A resolution that reads ``auth.branch_id`` can be redirected by the session
    rather than by the request — which is how the operator's branch and the stored
    branch diverged.  ``booking_target`` decides; ``auth`` only decides *access*.
    """
    resolve = _function(_module(), "_resolve_location")
    read = ast.walk(resolve)
    offenders = [node for node in read
                 if isinstance(node, ast.Attribute) and node.attr == "branch_id"
                 and isinstance(node.value, ast.Name) and node.value.id == "auth"]
    assert not offenders, (
        "_resolve_location must not read auth.branch_id: the branch is an argument "
        "(O-P3A6-22)")


def test_the_booking_authority_is_the_narrow_cross_branch_grant():
    may_book = _source(_function(_module(), "_may_book_branch"))
    assert "if branch_accessible(auth, branch_id):" in may_book, (
        "reading or acting in the branch is enough")
    assert 'if branch_id is None:' in may_book and "return False" in may_book, (
        "no branch is not permission")
    assert 'auth.has_capability("appointment.book_cross_branch", branch_id)' in may_book, (
        "cross-branch booking is that one capability, never a role name")


def test_both_written_branches_and_the_audit_follow_the_resolved_location():
    """``branch_for_appt`` and the audit event carry the resolved branch."""
    route = _source(_route(_module()))
    assert "branch_for_appt = (clinic.branch_id if clinic is not None" in route
    assert "else (booking_target or \"\")))" in route, (
        "an unresolved location falls back to the target the caller named, never "
        "to the token's branch")
    assert "branch_id=branch_for_appt," in route, "the row is written with it"
    assert route.count("branch_id=branch_for_appt") >= 3, (
        "the appointment row and both audit events carry the same branch")


def test_the_screen_sends_the_branch_it_displayed():
    page = BOOKING_PAGE.read_text(encoding="utf-8")
    assert "branch_id: book.branchId || branchContext || ''," in page, (
        "the payload names the branch; the server cannot otherwise tell a "
        "deliberate org-wide view from a branch-scoped one")
    assert "branchId: s.branch_id || book.branchId," in page, (
        "a picked slot overrides it with the branch that published the slot")

