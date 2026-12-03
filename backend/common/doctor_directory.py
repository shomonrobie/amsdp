"""Doctor-directory visibility policy (P-DRS-3, Product Owner decision 2026-12-02).

The Product Owner approved an **administrator-configurable** doctor directory with
two supported modes:

``own_profile_only``            — **DEFAULT.**  A doctor sees only their own record.
``branch_directory_read_only``  — a doctor sees their own record **and** a read-only
                                  directory of the doctors assigned to their own
                                  branch.

Where it is stored
------------------
On the existing ``organizations.config`` JSON — the same mechanism the
notification (``notification_config``), walk-in (``queue_config``) and
appointment (``appointment_config``) settings already use.  No new settings
table, no new settings subsystem, **no migration** (`.clinerules` §11; the
Product Owner's implementation instruction §1–§3).  The block is::

    {
      "doctor_directory": {
        "visibility": "own_profile_only",
        "updated_at": "2026-12-02T09:15:00+00:00",
        "updated_by": "<staff user id>"
      }
    }

Safe default
------------
A database without this key — every existing organization, including any
provisioned before this decision — behaves exactly like ``own_profile_only``.
A malformed, unknown or non-string value is read the same way rather than
raising: a corrupt configuration must never widen a doctor's reach, and must
never turn a directory read into a 500.

What this module is not
-----------------------
It holds the *policy* only: normalisation, validation, merge and the presentation
rule for a directory entry.  It opens no session and imports no model, so it is
pure and can be tested without a database.  The scope resolution that applies
the policy lives in ``doctor/directory.py``, the HTTP surface in
``organization/doctor_directory_config.py``, and the enforcement in
``doctor/main.py`` and ``doctor/profile.py``.

Sensitive fields
----------------
The Product Owner's requirement is explicit: directory access must not expose
personal mobile numbers "unless separately authorised by an existing approved
business rule".  No such rule grants a doctor another doctor's mobile number, so
:func:`redact_for_caller` blanks it for a doctor reading a colleague.  The
doctor's **own** record, every other role's view and the assistant's assigned
doctor(s) are unchanged — an assistant books for those doctors and has always
seen the number.
"""

#: Only the doctor's own record is inside the directory (the default).
OWN_PROFILE_ONLY = "own_profile_only"
#: The doctor's own record, plus a read-only view of their own branch's doctors.
BRANCH_DIRECTORY_READ_ONLY = "branch_directory_read_only"

#: The closed set of approved modes, in the order the settings screen offers them.
VISIBILITY_MODES: tuple[str, ...] = (OWN_PROFILE_ONLY, BRANCH_DIRECTORY_READ_ONLY)

#: What an organization without a stored setting behaves as (P-DRS-3).
DEFAULT_VISIBILITY = OWN_PROFILE_ONLY

#: The key inside ``organizations.config``.
CONFIG_KEY = "doctor_directory"


def _block(org_config=None) -> dict:
    """The stored ``doctor_directory`` block, or an empty dict.

    Anything that is not a mapping reads as ``{}`` — the block is configuration,
    not input, and a corrupt value must fall back to the default rather than
    raise inside a directory read.
    """
    raw = (org_config or {}).get(CONFIG_KEY)
    return raw if isinstance(raw, dict) else {}


def get_doctor_directory_config(org_config=None) -> dict:
    """The effective policy for one organization, plus its provenance.

    Single reader for the settings screen, the audit trail and the scope
    resolver, so they can never disagree about which mode is in force.  An
    unset, unknown or malformed value resolves to :data:`DEFAULT_VISIBILITY`
    **without raising**.
    """
    block = _block(org_config)
    visibility = block.get("visibility")
    if not isinstance(visibility, str) or visibility not in VISIBILITY_MODES:
        visibility = DEFAULT_VISIBILITY
    return {
        "visibility": visibility,
        "default_visibility": DEFAULT_VISIBILITY,
        "allowed_modes": list(VISIBILITY_MODES),
        "branch_directory_enabled": visibility == BRANCH_DIRECTORY_READ_ONLY,
        # Provenance is returned as text so a malformed value cannot break a
        # response; it is empty until an administrator has saved the setting.
        "updated_at": str(block.get("updated_at") or ""),
        "updated_by": str(block.get("updated_by") or ""),
    }


def branch_directory_enabled(org_config=None) -> bool:
    """True when the organization has switched doctors to the branch directory."""
    return get_doctor_directory_config(org_config)["visibility"] == \
        BRANCH_DIRECTORY_READ_ONLY


def merge_doctor_directory_config(org_config=None, updates=None) -> dict:
    """Return a NEW config dict with *updates* applied (never mutates input).

    ``None`` means "leave unchanged", exactly like the sibling settings, so a
    partial update cannot erase a value the caller did not name.  Validation is
    :func:`validate_updates`' job; this function stores what it is given.
    """
    merged = dict(org_config or {})
    block = dict(_block(merged))
    for key, value in (updates or {}).items():
        if value is not None:
            block[key] = value
    block.setdefault("visibility", DEFAULT_VISIBILITY)
    merged[CONFIG_KEY] = block
    return merged


def validate_updates(updates: dict) -> list[str]:
    """Return a list of human-readable validation errors (empty when valid).

    An unknown mode is refused rather than stored and silently defaulted: an
    operator must never be able to believe they opened a directory they did not.
    """
    errors = []
    visibility = (updates or {}).get("visibility")
    if visibility is not None and visibility not in VISIBILITY_MODES:
        errors.append(
            f"visibility must be one of {list(VISIBILITY_MODES)}, "
            f"not '{visibility}'")
    return errors


def public_view(organization_id: str, org_config=None) -> dict:
    """Client-safe policy payload — no secrets, no other tenant's data."""
    view = get_doctor_directory_config(org_config)
    return {"organization_id": organization_id, **view}


def is_self(doctor_id: str, own_doctor_ids=()) -> bool:
    """True when *doctor_id* is one of the caller's own doctor records."""
    return bool(doctor_id) and doctor_id in set(own_doctor_ids or ())


def redact_for_caller(payload: dict, caller_role: str,
                      own_doctor_ids=()) -> dict:
    """Return *payload* with the fields the caller may not see removed.

    Only a **doctor** reading **another doctor** is affected: their personal
    mobile number is blanked and ``mobile_visible`` says so, so the interface can
    show an honest placeholder instead of an empty cell that looks like missing
    data.  Every other combination is returned unchanged — the assistant's
    assigned doctor, the doctor's own record, and every non-clinical role, which
    keeps the existing contracts intact.

    ``mobile_visible`` is present on every doctor payload (additive), because a
    client must not have to infer the rule from the caller's role.
    """
    out = dict(payload or {})
    hidden = (caller_role == "doctor"
              and not is_self(out.get("id"), own_doctor_ids))
    if hidden:
        out["mobile"] = ""
        # The number is not merely absent: the server removed it.  Keeping the
        # presence signal separate from the value is what lets the UI explain.
        out["mobile_visible"] = False
    else:
        out["mobile_visible"] = True
    return out
