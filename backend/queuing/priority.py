"""Priority management — MP-09, Business Rules §28.

BR §28 in full, and what each clause becomes here:

1. *Super Admin defines available priority permissions/limits.*  The **capability**
   is fixed in the role matrix, not invented here: priority is authorised by
   ``queue.reorder`` — the capability that already governs *changing the order of
   a queue*, which is the only thing a priority flag does.  No new capability
   name, no change to ``PERMISSIONS`` and nothing added to
   ``DELEGABLE_CAPABILITIES``: a front-desk role that may reorder may therefore
   prioritise, and a doctor who may not reorder cannot.  (BR §28.2's "Facility
   Admin assigns priority permissions" is satisfied the way every other
   capability is: the administrator decides who holds the role or grant.  A
   per-facility *priority* grant that is separable from ``queue.reorder`` would be
   a new capability and is left as an owner decision, not smuggled in.)
2. *Authorized staff may assign/remove priority.*  One route, two actions,
   ``queue.reorder`` enforced **inside** the route so a refusal is recorded.
3. *Assignment/removal is audit logged.*  One ``queue.priority.assign`` /
   ``queue.priority.remove`` row with actor, role, reason and before/after
   ``{priority_level, priority_reason, position}``, plus an append-only entry in
   ``queue_entries.priority_history`` that survives removal.
4. *AMSDP does not assess or triage clinical urgency.*  There is no severity
   scale, no automatic promotion and no inference: the level is 0 or 1, chosen by
   a named human, with a reason.
5. *Priority affects queue ordering only according to facility policy and
   authorized action.*  ``common.config.get_priority_policy`` supplies
   ``front_of_queue`` (default) or ``flag_only``.  Under ``front_of_queue`` the
   entry moves to the end of the existing priority block through the ordinary
   position path, so a priority move is indistinguishable in the trail from a
   manual reorder; under ``flag_only`` nothing moves at all.

Why the queue is still ordered by ``position`` alone
----------------------------------------------------
A "priority" sort key read at query time would be a second ordering authority:
the staff list, the public display board and the patient's tracking page each
order by ``position``, and a board that sorted differently from the desk would be
worse than no priority feature at all.  Nothing in this module adds an
``ORDER BY``.  Assigning priority writes a *position*, exactly like a reorder, and
every reader keeps the one ordering it already had.

Why the lock covers the whole day queue, in one statement
---------------------------------------------------------
Two priority requests for *different* entries of the same doctor's queue must both
succeed.  When the first statement locked that one entry and the second locked the
whole queue, two concurrent callers could take their locks in opposite orders — A
holding entry 2 and waiting for entry 3, B holding entry 3 and waiting for entry 2
— and PostgreSQL resolved the deadlock by killing one of the two transactions, so
one caller got an error instead of a decision.  The route therefore decides scope
*without* a lock and then locks the doctor's whole day queue with a single
``FOR UPDATE`` in the queue's own display order (``position``, ``created_at``,
``id``): concurrent callers whose statements overlap see the same positions, walk
the same rows in the same order, and the second waits for the first instead of
dying — then reads the positions the first one committed.

What is deliberately **not** touched
------------------------------------
* appointment ``status``, ``appointment_date``, slot or token — BR §27.4/§27.6:
  a queue move must never silently change an appointment;
* other doctors' queues, other branches, other tenants (non-disclosing 404);
* the capacity guard — priority is a queue concept and allocates no seat.
"""

import logging
from datetime import datetime, timezone
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import text as sql_text

from common.audit import record_audit
from common.auth import AuthContext, branch_accessible, get_current_user
from common.config import DEFAULT_PRIORITY_POLICY, get_priority_policy
from common.database import SessionFactory
from common.denial_audit import DOMAIN_DENIAL_HEADER
from common.models import Organization, QueueEntry
from common.permissions import check_granted

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/queue", tags=["queue-priority"])

SERVICE = "queuing"

#: The capability that governs this operation (see the module docstring).
PRIORITY_CAPABILITY = "queue.reorder"

#: Audit actions — one per action, never a combined "priority.changed".
PRIORITY_ASSIGN_ACTION = "queue.priority.assign"
PRIORITY_REMOVE_ACTION = "queue.priority.remove"

#: The transition a prioritised entry moves through.  A reorder-style position
#: change reuses the existing ``queue.reposition`` event rather than inventing a
#: second way to say "this row moved".
REPOSITION_ACTION = "queue.reposition"

#: Approved actions and levels.  Level is a flag, not a severity scale (§28.5).
PRIORITY_ACTIONS = ("assign", "remove")
PRIORITY_NONE = 0
PRIORITY_SET = 1

#: Reason bounds.  BR §28 requires the change to be logged with its actor; the
#: reason is what makes the log useful months later, so it is required, short
#: enough to read in a list and long enough to say something.
MIN_REASON_LENGTH = 3
MAX_REASON_LENGTH = 200

#: Statuses a priority flag may be assigned to or removed from.  A served,
#: cancelled or no-show entry is history: changing its priority would rewrite
#: what happened, not describe what is happening (BR §40).
ACTIVE_STATUSES = ("waiting", "called", "in_consultation", "skipped")

#: Characters that must never reach a stored reason or an audit row: control
#: characters corrupt a log line, and a newline forges one.
_FORBIDDEN_REASON_CHARS = ("\r", "\n", "\t", "\x00")


class PriorityRequest(BaseModel):
    """The body of ``POST /api/v1/queue/{entry_id}/priority``.

    ``action`` is ``assign`` or ``remove`` — one endpoint, because both actions
    share the same gate, the same scope checks and the same audit shape, and a
    second route would be a second place for them to drift apart.
    """

    action: str = "assign"
    reason: str = ""


# ---------------------------------------------------------------------------
# Pure rules — no session, no request.  These are what the contract tests assert.
# ---------------------------------------------------------------------------

def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def parse_action(raw) -> str:
    """Return the requested action, or raise ``ValueError``.

    A missing or blank action defaults to ``assign`` (the common case and the
    safe-to-repeat one: an ``assign`` on an already-prioritised entry is refused
    rather than silently repeated).  Anything else that is not an approved action
    is refused by name, so the caller learns what the server accepts.
    """
    value = "" if raw is None else str(raw).strip().lower()
    if value == "":
        return "assign"
    if value not in PRIORITY_ACTIONS:
        raise ValueError(
            f"unknown action: {raw}; expected one of "
            f"{', '.join(PRIORITY_ACTIONS)}")
    return value


def normalise_reason(raw) -> str:
    """Validate and return the bounded reason for a priority change.

    Bounded because the reason is copied into an append-only audit row and onto
    the entry's own history: an unbounded field would let one request write an
    arbitrarily large record, and a multi-line one would let a caller forge the
    shape of a log line.  Raises ``ValueError`` with a caller-facing message; the
    route turns that into a 422.
    """
    if raw is None:
        raise ValueError("reason is required")
    text = str(raw)
    if any(char in text for char in _FORBIDDEN_REASON_CHARS):
        raise ValueError("reason must be a single line of text")
    text = text.strip()
    if text == "":
        raise ValueError("reason is required")
    if len(text) < MIN_REASON_LENGTH:
        raise ValueError(
            f"reason must be at least {MIN_REASON_LENGTH} characters")
    if len(text) > MAX_REASON_LENGTH:
        raise ValueError(
            f"reason must be at most {MAX_REASON_LENGTH} characters")
    return text


def priority_insert_index(levels,
                          policy: str = DEFAULT_PRIORITY_POLICY) -> Optional[int]:
    """Where a newly prioritised entry belongs, as an index into the queue.

    ``levels`` is the display order of the doctor's live queue **without** the
    entry being prioritised, each item the row's ``priority_level``.  The answer
    is the end of the existing priority block: a new priority does not leapfrog
    the emergencies already recorded (fairness among equals), it goes ahead of
    everyone who is not prioritised (which is what the word means).

    ``None`` means "the facility's policy does not move anybody" — ``flag_only``
    records the flag and leaves the queue exactly as it was (BR §28.6).
    """
    if policy != "front_of_queue":
        return None
    index = 0
    for level in levels:
        try:
            marked = int(level or 0) > 0
        except (TypeError, ValueError):
            marked = False
        if not marked:
            break
        index += 1
    return index


def needs_move(current_index: int, insert_at: Optional[int]) -> bool:
    """Does the entry actually have to move to reach *insert_at*?

    An entry already at or ahead of the insertion point needs no position write —
    which is what keeps a second assignment (or an assignment under
    ``flag_only``) from producing a meaningless ``queue.reposition`` row.
    """
    return insert_at is not None and insert_at < current_index


def plan_move(positions, current_index: int, insert_at: Optional[int]) -> list:
    """The position changes a priority move implies, as ``(index, old, new)``.

    ``positions`` is the display order of the live queue **including** the entry
    at ``current_index``.  Rows between the insertion point and the entry shift
    down one place; the entry takes the position the first of them held.  This is
    the same arithmetic the walk-in placement and manual reorder paths use, so a
    gapped queue (a cancellation leaves holes) keeps its order without being
    renumbered wholesale.
    """
    if not needs_move(current_index, insert_at):
        return []
    target = positions[insert_at]
    changes = [(index, positions[index], positions[index] + 1)
               for index in range(insert_at, current_index)]
    changes.append((current_index, positions[current_index], target))
    return changes


def priority_fields(entry) -> dict:
    """The priority half of an entry payload.

    ``priority`` is a boolean for the UI; ``priority_level`` is the stored value;
    ``priority_reason``/``_set_at``/``_set_by`` are the last change, and
    ``priority_history`` is the append-only trail (assignment *and* removal).
    Every field is additive, so an older client ignores it.
    """
    level = int(getattr(entry, "priority_level", 0) or 0)
    return {
        "priority": level > 0,
        "priority_level": level,
        "priority_reason": getattr(entry, "priority_reason", "") or "",
        "priority_set_at": (str(entry.priority_set_at)
                            if getattr(entry, "priority_set_at", None) else ""),
        "priority_set_by": getattr(entry, "priority_set_by", "") or "",
        "priority_history": list(getattr(entry, "priority_history", None) or []),
    }
# ---------------------------------------------------------------------------
# Denial accounting (the same contract MP-46 established for display admin)
# ---------------------------------------------------------------------------

def _denied(session, auth: AuthContext, *, status_code: int, reason: str,
            detail: str, entry=None, entry_id: str = "") -> None:
    """Record one refused priority request, then answer with *status_code*.

    The row is written **before** the refusal, and the response carries
    :data:`DOMAIN_DENIAL_HEADER` so ``common/denial_audit.py`` skips its generic
    ``request.denied`` row: one denial, one row (Q-2 §10).  ``capability`` is on
    every row because a refusal has to say what was missing, not only that
    something was.  A cross-tenant 404 has no resolved row, so the caller's own
    target id is recorded — it discloses nothing the caller did not send.
    """
    recorded = False
    try:
        record_audit(session, service=SERVICE, org_id=auth.organization_id,
                     branch_id=(entry.branch_id if entry is not None
                                else auth.branch_id or None),
                     action="queue.priority.denied",
                     target_type="queue_entry",
                     target_id=(entry.id if entry is not None else entry_id),
                     actor_id=auth.user_id, actor_role=auth.role,
                     after={"status": status_code,
                            "capability": PRIORITY_CAPABILITY,
                            "request": detail},
                     reason=reason)
        session.commit()
        recorded = True
    except Exception:                       # pragma: no cover - defensive
        session.rollback()
    headers = {DOMAIN_DENIAL_HEADER: "queue.priority.denied"} if recorded else None
    raise HTTPException(status_code, detail, headers=headers)


def _require_reorder(session, auth: AuthContext) -> None:
    """``queue.reorder`` — or a recorded 403, before any lookup happens.

    Deciding the capability *here* rather than through a dependency is what makes
    a refusal auditable, and doing it before the entry lookup is what stops the
    endpoint being an existence oracle: a caller without the capability cannot
    tell a foreign entry id from an unknown one.
    """
    granted = [row["capability"] for row in (auth.capability_grants or [])]
    if not check_granted(PRIORITY_CAPABILITY, auth.role, granted):
        _denied(session, auth, status_code=403,
                reason="insufficient permissions",
                detail="insufficient permissions")


# ---------------------------------------------------------------------------
# Scope
# ---------------------------------------------------------------------------

def _scoped_entry(session, auth: AuthContext, entry_id: str) -> QueueEntry:
    """Scope one entry; cross-tenant/branch/doctor is a 404.

    Decided **without** a lock: the lock is taken afterwards, over the doctor's
    whole day queue in one ordered statement (:func:`_lock_day_queue`).  Locking
    the entry first and the queue second is what let two concurrent requests take
    their locks in opposite orders and deadlock — see the module docstring.

    Nothing is written here, so the answer is the same one the old locked read
    gave: a foreign entry id, a foreign branch and a foreign doctor are all the
    same non-disclosing 404, each recorded once.
    """
    entry = session.query(QueueEntry).filter(
        QueueEntry.id == entry_id,
        QueueEntry.organization_id == auth.organization_id,
    ).first()
    if entry is None:
        _denied(session, auth, status_code=404,
                reason="queue entry not found",
                detail="queue entry not found", entry_id=entry_id)
    if not branch_accessible(auth, entry.branch_id):
        _denied(session, auth, status_code=404,
                reason="queue entry not found",
                detail="queue entry not found", entry_id=entry_id)
    if auth.role in ("doctor", "assistant"):
        if not auth.can_access_doctor(entry.doctor_id):
            _denied(session, auth, status_code=404,
                    reason="queue entry not found",
                    detail="queue entry not found", entry_id=entry_id)
    return entry


#: Separates the parts of an advisory-lock key.  A control character cannot
#: appear in an organization id, a doctor id or an ISO date, so the composed key
#: is unambiguous.
_ADVISORY_KEY_SEPARATOR = "\x1f"


def _serialise_queue_decisions(session, entry: QueueEntry) -> None:
    """Serialise priority decisions on one doctor's queue-day.

    A transaction-scoped advisory lock on ``(organization, doctor, date)``: the
    second decision for the same queue waits for the first to commit, whichever
    rows happen to exist and whichever rows a statement happens to lock.

    This exists because *row* locks turned out not to be enough.  Run 69 lost a
    request to a deadlock (one caller was killed as the deadlock victim); the
    ordered single statement fixed that, and run 71 then failed differently — two
    decisions that each read the queue before either wrote it, leaving two
    entries sharing position 1.  A promise that "two concurrent assignments leave
    a unique, ordered queue" cannot rest on which rows a query plan happens to
    hold; it needs a lock taken on the *decision*, before anything is read.

    PostgreSQL releases it at the end of the transaction, so a refusal that
    commits its denial row releases it too.  Nothing else in the service takes
    this key, and no caller takes a second one, so it cannot form a cycle with
    the row locks the rest of ``queuing`` uses.
    """
    key = _ADVISORY_KEY_SEPARATOR.join(
        str(part) for part in (entry.organization_id, entry.doctor_id,
                               entry.date))
    session.execute(
        sql_text("SELECT pg_advisory_xact_lock(hashtext(:key)::bigint)"),
        {"key": key})


def _lock_day_queue(session, entry: QueueEntry) -> list:
    """Lock every row of that doctor's day queue in one ordered statement.

    The order is the queue's own — ``position``, then ``created_at``, then ``id``
    — and it does two jobs at once.  It is still *only* position that orders the
    queue (nothing here sorts by priority), and it is what makes the statement
    safe to run concurrently: PostgreSQL locks rows in the order it returns them,
    so two callers whose statements overlap see the same committed positions,
    walk the same rows in the same order, and wait for each other on the first
    contended row.  Taking one lock per request in request order — entry first,
    queue second — is what let two callers form a cycle and left one of them dead.

    ``id`` is the tie-break that makes two rows sharing a position sort the same
    way for every caller.  Every status is locked, not only the live ones: an
    entry that has since finished must still be read under the lock to be refused
    as finished (422) rather than reported missing (404).

    ``populate_existing`` because :func:`_scoped_entry` has already put these rows
    in the session's identity map, and the values that matter from here on are the
    ones a concurrent caller may just have committed.
    """
    rows = session.query(QueueEntry).filter(
        QueueEntry.organization_id == entry.organization_id,
        QueueEntry.doctor_id == entry.doctor_id,
        QueueEntry.date == entry.date,
    ).order_by(QueueEntry.position, QueueEntry.created_at, QueueEntry.id
               ).with_for_update().populate_existing().all()
    return list(rows)


def _live(rows) -> list:
    """The live rows of the locked queue, in the order the lock returned them.

    Scope matches token allocation (``doctor_id`` + ``date`` + organization), not
    the branch-filtered UI view: positions are per doctor, and reordering a subset
    would collide with the rows the caller cannot see.  Filtering a sorted list
    keeps the sort, so this adds no second ordering authority.
    """
    return [row for row in rows if row.status in ACTIVE_STATUSES]


def _policy_for(session, auth: AuthContext) -> str:
    """The facility's priority policy (BR §28.6)."""
    org = session.query(Organization).filter(
        Organization.id == auth.organization_id).first()
    return get_priority_policy(org.config if org is not None else None)





# ---------------------------------------------------------------------------
# The route
# ---------------------------------------------------------------------------

@router.post("/{entry_id}/priority")
def set_priority(entry_id: str, data: PriorityRequest,
                 auth: AuthContext = Depends(get_current_user)):
    """Assign or remove priority on one queue entry (BR §28).

    ``assign`` marks the entry and — under the facility's ``front_of_queue``
    policy — moves it to the end of the priority block through the ordinary
    position path.  ``remove`` clears the flag and moves nobody.  Both write one
    audit row carrying actor, the governing capability, reason and the
    before/after priority level and position, and both append to the entry's
    append-only ``priority_history``.

    Nothing here touches the appointment, its slot, its token, or any other
    doctor's queue.
    """
    session = SessionFactory()
    try:
        _require_reorder(session, auth)
        entry = _scoped_entry(session, auth, entry_id)
        _serialise_queue_decisions(session, entry)
        locked = _lock_day_queue(session, entry)
        entry = next((row for row in locked if row.id == entry.id), None)
        if entry is None:
            # Gone between the scope read and the lock.  Still a non-disclosing
            # 404, recorded like every other refusal.
            _denied(session, auth, status_code=404,
                    reason="queue entry not found",
                    detail="queue entry not found", entry_id=entry_id)
        try:
            action = parse_action(data.action)
            reason = normalise_reason(data.reason)
        except ValueError as exc:
            _denied(session, auth, status_code=422,
                    reason="invalid priority request", detail=str(exc),
                    entry=entry)
        if entry.status not in ACTIVE_STATUSES:
            _denied(session, auth, status_code=422,
                    reason="entry not active",
                    detail=f"cannot manage priority for a {entry.status} entry",
                    entry=entry)

        policy = _policy_for(session, auth)
        ordered = _live(locked)
        index = next((i for i, row in enumerate(ordered) if row.id == entry.id),
                     None)
        if index is None:
            # The entry is not in its own live queue (its status changed between
            # the lock and the read). Treat it as the last row rather than
            # guessing an index: no other row will move.
            ordered = ordered + [entry]
            index = len(ordered) - 1

        before = {"priority_level": int(entry.priority_level or 0),
                  "priority_reason": entry.priority_reason or "",
                  "position": entry.position}
        moved = 0


        if action == "assign":
            if before["priority_level"] > 0:
                _denied(session, auth, status_code=422,
                        reason="already prioritised",
                        detail="entry is already prioritised", entry=entry)
            insert_at = priority_insert_index(
                [row.priority_level for row in ordered if row.id != entry.id],
                policy)
            for row_index, old, new in plan_move([r.position for r in ordered],
                                                 index, insert_at):
                row = ordered[row_index]
                history = list(row.position_history or [])
                history.append({"from": old, "to": new, "actor": auth.user_id,
                                "reason": f"priority assignment ({policy})",
                                "at": _now_iso()})
                row.position_history = history
                row.position = new
                record_audit(session, service=SERVICE,
                             org_id=row.organization_id,
                             branch_id=row.branch_id,
                             action=REPOSITION_ACTION,
                             target_type="queue_entry", target_id=row.id,
                             actor_id=auth.user_id, actor_role=auth.role,
                             before={"position": old}, after={"position": new},
                             reason=f"priority assignment ({policy})")
                moved += 1
            entry.priority_level = PRIORITY_SET
            entry.priority_reason = reason
            entry.priority_set_at = datetime.now(timezone.utc)
            entry.priority_set_by = auth.user_id
            action_name = PRIORITY_ASSIGN_ACTION
        else:
            if before["priority_level"] == 0:
                _denied(session, auth, status_code=422,
                        reason="not prioritised",
                        detail="entry is not prioritised", entry=entry)
            # Removal clears the flag.  It does **not** move the patient back to
            # a remembered position: that would be an unreviewed reorder performed
            # by whoever clicked "remove", and BR §27.4 forbids a queue action
            # from silently changing what came before it.  A staff member who
            # wants the row moved uses the reorder/reposition action, which is
            # authorised and audited on its own terms.
            entry.priority_level = PRIORITY_NONE
            entry.priority_reason = ""
            entry.priority_set_at = datetime.now(timezone.utc)
            entry.priority_set_by = auth.user_id
            action_name = PRIORITY_REMOVE_ACTION

        history = list(entry.priority_history or [])
        history.append({"action": action, "level": int(entry.priority_level),
                        "reason": reason, "actor": auth.user_id,
                        "role": auth.role, "position": entry.position,
                        "previous_position": before["position"],
                        "policy": policy, "at": _now_iso()})
        entry.priority_history = history

        after = {"priority_level": int(entry.priority_level),
                 "priority_reason": entry.priority_reason or "",
                 "position": entry.position, "policy": policy,
                 "status": entry.status, "moved_rows": moved}
        record_audit(session, service=SERVICE, org_id=entry.organization_id,
                     branch_id=entry.branch_id, action=action_name,
                     target_type="queue_entry", target_id=entry.id,
                     actor_id=auth.user_id, actor_role=auth.role,
                     before=before, after=after, reason=reason)
        session.commit()

        if moved:
            # Sequence 3: a priority move changes everybody's expected time.
            try:
                from common.notifications import hooks as notification_hooks
                notification_hooks.on_queue_changed(
                    entry.organization_id, entry.doctor_id, entry.date,
                    f"priority {action} for token {entry.token}")
            except Exception:               # pragma: no cover - best effort
                logger.warning("priority notification hook failed",
                               exc_info=False)

        payload = {"id": entry.id, "queue_entry_id": entry.id,
                   "organization_id": entry.organization_id,
                   "branch_id": entry.branch_id, "doctor_id": entry.doctor_id,
                   "date": str(entry.date), "token": entry.token,
                   "position": entry.position, "status": entry.status,
                   "priority_policy": policy, "moved_rows": moved}
        payload.update(priority_fields(entry))
        return payload
    except HTTPException:
        session.rollback(); raise
    except Exception:
        session.rollback(); raise
    finally:
        session.close()
