"""Doctor-name announcement policy for queue-entry payloads (2026-11-30).

The product-owner decision *Include Doctor's Name in Queue Announcements*
supersedes the earlier rule that kept doctors' names out of the announcement
(OD-3 / ANN-007). The effective value is an organization/branch configuration
resolved by :func:`common.config.get_doctor_name_announcement_config`; this module
is the one place the queuing service reads it.

Two additive fields travel on every queue entry:

``include_doctor_name``
    whether the announcement for *this* entry may speak the doctor's name.
    Always present, so a client never has to guess, and ``false`` when nothing is
    configured — an installation that upgrades into this feature stays silent
    until an administrator turns it on (requirement 7).

``doctor_name_policy_source``
    ``"branch"`` | ``"organization"`` | ``"platform"`` | ``"default"`` — why the
    value is what it is. Read-only provenance: it lets an operator verify which
    authority is in force without opening the administration screen.

Resolution is batched per page (one query per model for the whole page, the same
pattern ``_rooms_for`` uses), so a queue of *N* entries costs two queries, never
*N*.
"""

from common.config import get_doctor_name_announcement_config
from common.models import Branch, Organization


def policies_for_entries(session, entries) -> dict:
    """``{(organization_id, branch_id): resolved policy}`` for a page of entries."""
    pairs = {(getattr(entry, "organization_id", None),
              getattr(entry, "branch_id", None)) for entry in entries or []}
    pairs.discard((None, None))
    if not pairs:
        return {}

    org_ids = {org_id for org_id, _ in pairs if org_id}
    branch_ids = {branch_id for _, branch_id in pairs if branch_id}

    org_configs = {}
    if org_ids:
        org_configs = {row.id: row.config for row in session.query(Organization)
                       .filter(Organization.id.in_(org_ids)).all()}
    branch_configs = {}
    if branch_ids:
        branch_configs = {row.id: row.config for row in session.query(Branch)
                          .filter(Branch.id.in_(branch_ids)).all()}

    return {
        pair: get_doctor_name_announcement_config(
            org_configs.get(pair[0]), branch_configs.get(pair[1]))
        for pair in pairs
    }


def policy_for_entry(session, entry) -> dict:
    """The resolved policy for a single entry (single-entry action responses)."""
    policy = policies_for_entries(session, [entry]).get(
        (getattr(entry, "organization_id", None),
         getattr(entry, "branch_id", None)))
    return policy or get_doctor_name_announcement_config()


def announcement_fields(policy) -> dict:
    """The additive payload fields; ``include_doctor_name`` is never absent."""
    resolved = policy or get_doctor_name_announcement_config()
    return {
        "include_doctor_name": bool(resolved.get("include_doctor_name")),
        "doctor_name_policy_source": resolved.get("source", "default"),
    }
