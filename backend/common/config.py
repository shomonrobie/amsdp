"""AMSDP org/branch queue configuration helpers (default-disabled).

Reads ``queue_config`` from the Organization ``config`` JSON:

    {
      "queue_config": {
        "walk_in_policy": "end_of_queue" | "first_come"
                          | "reserved_capacity" | "staff_placement",
        "walk_in_reserve_mode": "percent" | "count",
        "walk_in_reserve_value": int,   # percent of capacity, or fixed count
        "allowed_walk_in_policies": ["end_of_queue", ...]   # platform set
      }
    }

Default: no reservation configured, placement ``end_of_queue`` — behaviour
identical to prior releases.
"""

#: Walk-in placement policies (Business Rules §25).  The platform set: BR §25
#: says a *Super Admin defines the available options* and the *Facility Admin
#: selects* one, so this tuple is the superset a facility may be allowed to
#: choose from, and ``allowed_walk_in_policies`` narrows it per organization.
WALK_IN_POLICIES = ("end_of_queue", "first_come", "reserved_capacity",
                    "staff_placement")

#: The behaviour that reorders the least, and therefore the fallback for a
#: missing, unknown or no-longer-allowed policy.
DEFAULT_WALK_IN_POLICY = "end_of_queue"

#: Upper bounds for the reserve configuration.  100 % reserves the whole day;
#: the booking path already refuses to reserve more than the slot holds.
MAX_WALK_IN_RESERVE_PERCENT = 100
MAX_WALK_IN_RESERVE_COUNT = 100

# ---------------------------------------------------------------------------
# Organisation types (POB-01) — the approved vocabulary and its validation
# ---------------------------------------------------------------------------
# The Product Owner's baseline decision, verbatim:
#
#     POB-01 — Organisation types. Supported types: Hospital, Clinic,
#     Diagnostic Center, and Independent Doctor / Chamber.
#
# Four types, not five.  The vertical-slice task list writes the fourth as
# "independent doctor, chamber", which reads as two; the baseline decision is
# the authority (`.clinerules` §1, §2) and names **one** type with two
# acceptable spellings.  ``independent_doctor`` is that type's slug, and
# ``"chamber"`` is accepted as an *input alias* for it, so an operator who types
# the second spelling gets the same organisation type rather than a 422.
#
# **Why slugs, and why these four.**  ``organizations.facility_type`` already
# exists (``String(50)``, default ``"hospital"``) and already holds data: the
# seeds and the demo tenant store ``"hospital"`` and ``"clinic"``.  A canonical
# vocabulary therefore has to *contain* those two values rather than rename
# them, or validating the column would mean rewriting live rows — a business-data
# act this phase is explicitly not authorised to perform (Task List VS-02 P10:
# "existing branch rows preserved, never rewritten").  ``hospital`` and
# ``clinic`` are consequently kept as slugs, and the two types that never had a
# stored value get stable new ones.
#
# **This tuple is a validation vocabulary, not a privilege.**  Nothing here
# enables a behaviour.  In particular the doctor-only queue-calling default
# below stays driven by :data:`DOCTOR_ONLY_FACILITY_TYPES`, which is still empty
# pending the Product Owner's separate decision (owner decision D): an
# organisation type is *stored* here and *activated* only by the phase that owns
# the behaviour (Task List VS-02 P4 — "stored here, activated later, never
# silently switched on").

#: The approved organisation types, in the order the interface offers them
#: (POB-01).  A stored value outside this tuple is **not** rejected on read —
#: see :func:`normalise_org_type` — so legacy rows keep working.
ORG_TYPES: tuple[str, ...] = (
    "hospital",
    "clinic",
    "diagnostic_center",
    "independent_doctor",
)

#: What a new organisation is when the caller names no type.  It is the
#: column's own default, so creating an organisation without a type keeps
#: behaving exactly as it did before this vocabulary existed.
ORG_TYPE_DEFAULT = "hospital"

#: Both labels for every approved type, in the interface's own languages.
#: Carried here so a report, a test or a future server-rendered surface can
#: name a type without duplicating the vocabulary; the frontend keeps a mirror
#: that ``frontend/tests/organization.test.mjs`` pins against this table.
ORG_TYPE_LABELS: dict[str, dict[str, str]] = {
    "hospital":          {"bn": "হাসপাতাল",       "en": "Hospital"},
    "clinic":            {"bn": "ক্লিনিক",         "en": "Clinic"},
    "diagnostic_center": {"bn": "ডায়াগনস্টিক সেন্টার", "en": "Diagnostic Center"},
    "independent_doctor": {"bn": "স্বতন্ত্র ডাক্তার / চেম্বার",
                           "en": "Independent Doctor / Chamber"},
}

#: Input spellings that are accepted for an approved type and normalised onto
#: its slug.  POB-01's own wording, formatted as an operator might type it —
#: "Diagnostic Center" and the British "Diagnostic Centre"; "Independent Doctor"
#: and "Chamber".  Aliases are *input only*: the canonical slug is what is stored,
#: so the column cannot accumulate a second vocabulary.
ORG_TYPE_ALIASES: dict[str, str] = {
    "diagnostic center": "diagnostic_center",
    "diagnostic centre": "diagnostic_center",
    "diagnostic_centre": "diagnostic_center",
    "independent doctor": "independent_doctor",
    "independent doctor / chamber": "independent_doctor",
    "independent doctor/chamber": "independent_doctor",
    "chamber": "independent_doctor",
    "doctor chamber": "independent_doctor",
}


def normalise_org_type(value) -> str:
    """The canonical slug for *value*, or ``""`` when it is not an approved type.

    Never guesses and never coerces: an unrecognised value returns the empty
    string so the caller can refuse the request with the approved list, rather
    than silently storing whatever arrived.  ``""`` in means ``""`` out — a
    caller that wants the default must apply :data:`ORG_TYPE_DEFAULT` itself.
    """
    if not isinstance(value, str):
        return ""
    raw = " ".join(value.strip().lower().replace("_", " ").replace("-", " ").split())
    if not raw:
        return ""
    slug = raw.replace(" ", "_")
    if slug in ORG_TYPES:
        return slug
    return ORG_TYPE_ALIASES.get(raw) or ORG_TYPE_ALIASES.get(slug) or ""


def is_supported_org_type(value) -> bool:
    """True when *value* names an approved organisation type (POB-01)."""
    return normalise_org_type(value) != ""


# ---------------------------------------------------------------------------
# Priority policy (BR §28, MP-09)
# ---------------------------------------------------------------------------
# BR §28.6 — *"Priority affects queue ordering only according to facility policy
# and authorized action."*  The two approved behaviours are:
#
# ``front_of_queue``
#     assigning priority moves the entry ahead of every entry that is not
#     prioritised, at the end of the existing priority block.  The move is an
#     ordinary position change: it appends to ``position_history`` and writes one
#     ``queue.reposition`` audit event per row that shifts, exactly like a manual
#     reorder (BR §27.2, §40).
# ``flag_only``
#     assigning priority records the flag and the reason and moves nobody.  A
#     facility that wants priority to be visible but not to reorder uses this.
#
# Neither behaviour invents a second ordering authority: the queue is ordered by
# ``position`` and by nothing else, so the staff list, the public display and the
# patient tracking view cannot disagree about who is next.
PRIORITY_POLICIES = ("front_of_queue", "flag_only")

#: The default is the behaviour staff expect from the word "priority" (BR §26
#: lists "authorized priority entries" as a queue content type).  A facility that
#: wants flag-only says so; nothing is reordered by a configuration default.
DEFAULT_PRIORITY_POLICY = "front_of_queue"


def allowed_walk_in_policies(org_config=None) -> list:
    """The placement policies this organization may select.

    A platform administrator can narrow the set through
    ``queue_config.allowed_walk_in_policies``; everyone else inherits the
    platform set.  An empty or malformed value means *the platform set* — a
    corrupt block must not leave a facility with no usable policy at all.
    """
    raw = ((org_config or {}).get("queue_config") or {}).get(
        "allowed_walk_in_policies")
    if not isinstance(raw, (list, tuple)):
        return list(WALK_IN_POLICIES)
    allowed = [p for p in WALK_IN_POLICIES if p in raw]
    return allowed or list(WALK_IN_POLICIES)


def get_queue_config(org_config=None) -> dict:
    """The organisation's queue configuration block, with safe fallbacks.

    Two things are read from ``queue_config``: the walk-in **reserve split**
    (how much published capacity is held back from advance bookings) and the
    walk-in **placement policy** (where a walk-in joins the queue).  Both live
    in one block so a facility has one queue policy to read and one to audit.

    Every malformed value falls back rather than raising: a corrupt
    configuration block must never make enqueueing or booking answer a 500, and
    it must never widen a privilege.  A policy that is not in the allowed set
    falls back to :data:`DEFAULT_WALK_IN_POLICY`, which is the behaviour that
    reorders the least.
    """
    cfg = (org_config or {}).get("queue_config") or {}
    mode = cfg.get("walk_in_reserve_mode")
    if mode not in ("percent", "count"):
        mode = "percent"
    try:
        value = int(cfg.get("walk_in_reserve_value") or 0)
    except (TypeError, ValueError):
        value = 0
    allowed = allowed_walk_in_policies(org_config)
    policy = cfg.get("walk_in_policy")
    if not isinstance(policy, str) or policy not in allowed:
        policy = (DEFAULT_WALK_IN_POLICY if DEFAULT_WALK_IN_POLICY in allowed
                  else allowed[0])
    return {"walk_in_reserve_mode": mode,
            "walk_in_reserve_value": max(value, 0),
            "walk_in_policy": policy,
            "allowed_walk_in_policies": allowed,
            # BR §28.6 / MP-09.  Read through this one function so the priority
            # route, the settings view and the audit trail cannot disagree about
            # which behaviour is in force.
            "priority_policy": get_priority_policy(org_config)}


def get_priority_policy(org_config=None) -> str:
    """The facility's priority-ordering policy (BR §28.6, MP-09).

    Returns one of :data:`PRIORITY_POLICIES`.  An unset, unknown or malformed
    value falls back to :data:`DEFAULT_PRIORITY_POLICY` **without raising**: a
    corrupt ``queue_config`` block must never make assigning priority answer a
    500, and — the important half — it must never silently promote a facility to
    the behaviour nobody chose.
    """
    cfg = (org_config or {}).get("queue_config") or {}
    value = cfg.get("priority_policy")
    if isinstance(value, str) and value in PRIORITY_POLICIES:
        return value
    return DEFAULT_PRIORITY_POLICY


def reserved_for_capacity(capacity: int, org_config=None) -> int:
    """Number of slots reserved for walk-ins for a capacity of *capacity*."""
    cfg = get_queue_config(org_config)
    value = cfg["walk_in_reserve_value"]
    if value <= 0 or capacity <= 0:
        return 0
    if cfg["walk_in_reserve_mode"] == "count":
        return min(value, capacity)
    return int(round(capacity * value / 100.0))


def get_walk_in_config(org_config=None) -> dict:
    """The effective walk-in policy for one organization, plus its provenance.

    The effective values come from :func:`get_queue_config` so the queuing
    service, the booking path and this view can never disagree.  ``updated_at``
    and ``updated_by`` are whatever the last administrative write recorded; they
    are returned as strings so a malformed value cannot break a response.
    """
    cfg = get_queue_config(org_config)
    stored = (org_config or {}).get("queue_config") or {}
    cfg["updated_at"] = str(stored.get("updated_at") or "")
    cfg["updated_by"] = str(stored.get("updated_by") or "")
    return cfg


def merge_walk_in_config(org_config, updates: dict) -> dict:
    """Return a copy of *org_config* with the walk-in policy fields applied.

    ``None`` means "leave unchanged", exactly like
    :func:`merge_appointment_config`, so a partial update never erases a value
    the caller did not name.
    """
    merged = dict(org_config or {})
    block = dict(merged.get("queue_config") or {})
    block.update({k: v for k, v in (updates or {}).items() if v is not None})
    merged["queue_config"] = block
    return merged


#: Staff override policy (AMSDP-APPT-OWNER-DECISIONS-01, owner decision Q1).
#:
#: An outside-session ("unscheduled") appointment is limited per doctor per day,
#: so the override cannot become an unlimited dumping ground.  Five is the
#: default for a chamber that normally sees scheduled patients and takes a few
#: walk-ins; an organization that needs more sets it explicitly through
#: ``PUT /api/v1/orgs/{id}/appointment-config`` (audited, Q5).
#:
#: ``allow_unscheduled`` is the organization's switch: when an organization turns
#: the override off, outside-session bookings are refused outright rather than
#: silently accepted under the limit.
DEFAULT_UNSCHEDULED_DAILY_LIMIT = 5
MAX_UNSCHEDULED_DAILY_LIMIT = 100


def get_appointment_config(org_config=None) -> dict:
    """Read ``appointment_config`` from the Organization ``config`` JSON.

    Unknown or malformed values fall back to the defaults rather than raising: a
    corrupt configuration block must never make booking answer a 500.
    """
    cfg = (org_config or {}).get("appointment_config") or {}
    try:
        limit = int(cfg.get("unscheduled_daily_limit",
                            DEFAULT_UNSCHEDULED_DAILY_LIMIT))
    except (TypeError, ValueError):
        limit = DEFAULT_UNSCHEDULED_DAILY_LIMIT
    limit = min(max(limit, 1), MAX_UNSCHEDULED_DAILY_LIMIT)
    allow = cfg.get("allow_unscheduled", True)
    if not isinstance(allow, bool):
        allow = True
    return {"unscheduled_daily_limit": limit, "allow_unscheduled": allow}


def merge_appointment_config(org_config, updates: dict) -> dict:
    """Return a copy of *org_config* with *updates* applied to the policy block."""
    current = get_appointment_config(org_config)
    current.update({k: v for k, v in (updates or {}).items() if v is not None})
    merged = dict(org_config or {})
    merged["appointment_config"] = current
    return merged



# ---------------------------------------------------------------------------
# Attendance policy — no-show grace and late arrival (BR §20, §21; MP-14)
# ---------------------------------------------------------------------------
# BR §20.1 — a facility configures a **no-show grace period**; §20.2 — after the
# scheduled time plus that grace the system *may flag a potential no-show*;
# §20.3 — it must never assert that the patient failed to attend; §20.4 — staff
# confirms ``NO_SHOW``.  BR §21.1–§21.2 — a late arrival is *indicated* according
# to a configured rule; §21.6 — with no grace configured the indicator uses zero
# minutes and nothing is cancelled or marked automatically.
#
# Two numbers, both minutes, both deliberately small: a grace period is a
# reception-desk tolerance, not a policy about the patient.
DEFAULT_NO_SHOW_GRACE_MINUTES = 15
MAX_NO_SHOW_GRACE_MINUTES = 240
#: BR §21.6's literal rule: unconfigured late grace is **zero**, not "no
#: indicator".  With zero the lateness line appears at the scheduled minute.
DEFAULT_LATE_GRACE_MINUTES = 0
MAX_LATE_GRACE_MINUTES = 240

# ---------------------------------------------------------------------------
# Cancellation policy — a configured deadline (BR §19; MP-15)
# ---------------------------------------------------------------------------
# BR §19.1 — the policy is configurable; §19.2 — support configurable deadlines
# and exceptional cancellation permissions; §19.4 — a late/exceptional
# cancellation *may* require higher permission; §19.8 — **if no deadline is
# configured, an authorised staff member may cancel at any time**, with reason
# and audit.  Hence ``0`` means "no deadline" and is the default: adding this
# feature must not suddenly refuse cancellations that used to be allowed.
DEFAULT_CANCELLATION_CUTOFF_MINUTES = 0
#: One week.  A longer cutoff would make ordinary cancellation impossible for a
#: booking made close to the day; the ceiling is the platform's outer limit.
MAX_CANCELLATION_CUTOFF_MINUTES = 10080


def _bounded_int(value, default: int, low: int, high: int) -> int:
    """A stored number, clamped into ``low..high``; never raises."""
    try:
        number = int(value)
    except (TypeError, ValueError):
        return default
    return min(max(number, low), high)


def get_attendance_config(org_config=None) -> dict:
    """The facility's no-show and late-arrival graces (BR §20.1, §21.1, §21.6).

    Read from the same ``appointment_config`` block as the rest of the policy, so
    a facility has one appointment policy to read and one to audit.  Every
    malformed value falls back rather than raising, and **zero is preserved** for
    the late grace, because BR §21.6 makes zero a meaningful configuration rather
    than a missing one.
    """
    cfg = (org_config or {}).get("appointment_config") or {}
    if not isinstance(cfg, dict):
        cfg = {}
    return {
        "no_show_grace_minutes": _bounded_int(
            cfg.get("no_show_grace_minutes"), DEFAULT_NO_SHOW_GRACE_MINUTES,
            0, MAX_NO_SHOW_GRACE_MINUTES),
        "late_grace_minutes": _bounded_int(
            cfg.get("late_grace_minutes"), DEFAULT_LATE_GRACE_MINUTES,
            0, MAX_LATE_GRACE_MINUTES),
        "max_no_show_grace_minutes": MAX_NO_SHOW_GRACE_MINUTES,
        "max_late_grace_minutes": MAX_LATE_GRACE_MINUTES,
    }


def get_cancellation_config(org_config=None) -> dict:
    """The facility's cancellation deadline (BR §19.1, §19.2, §19.8).

    ``cutoff_minutes = 0`` means **no deadline configured**, which BR §19.8 turns
    into "an authorised staff member may cancel at any time, with reason and
    audit entry" — so zero is the default and the pre-existing behaviour.
    """
    cfg = (org_config or {}).get("appointment_config") or {}
    if not isinstance(cfg, dict):
        cfg = {}
    return {
        "cutoff_minutes": _bounded_int(
            cfg.get("cancellation_cutoff_minutes"),
            DEFAULT_CANCELLATION_CUTOFF_MINUTES, 0,
            MAX_CANCELLATION_CUTOFF_MINUTES),
        "max_cutoff_minutes": MAX_CANCELLATION_CUTOFF_MINUTES,
    }


# ---------------------------------------------------------------------------
# Overbooking policy (BR §22, MP-13)
# ---------------------------------------------------------------------------
# BR §22.1 — *"Overbooking is configurable and disabled by default."*  The keys
# live in the same ``appointment_config`` block as the unscheduled override, so a
# facility has one appointment policy to read and one to audit.
#
#   {
#     "appointment_config": {
#       "overbooking_enabled":   bool,          # default False
#       "overbooking_allowance": int,           # extra seats per slot, 1..5
#       "overbooking_doctor_ids": [str],        # empty = every doctor
#       "overbooking_branch_id": str,           # "" or absent = every branch
#       "overbooking_date_from": "YYYY-MM-DD",  # absent = no lower bound
#       "overbooking_date_to":   "YYYY-MM-DD"   # absent = no upper bound
#     }
#   }
#
# BR §22.2 makes the platform the outer limit ("within Super Admin limits"), so
# the ceiling is a code constant rather than a per-tenant value: a Facility Admin
# may choose 1..``MAX_OVERBOOKING_ALLOWANCE`` and no more.  Every malformed value
# falls back to the default **without raising** — a corrupt block must never make
# booking answer a 500, and it must never widen an allowance either.
DEFAULT_OVERBOOKING_ENABLED = False
DEFAULT_OVERBOOKING_ALLOWANCE = 1
MAX_OVERBOOKING_ALLOWANCE = 5


def _iso_day(value):
    """``YYYY-MM-DD`` for a date, datetime or ISO string; ``None`` if unreadable.

    A bound that cannot be read is **not** silently treated as "no bound": the
    caller marks the whole policy invalid instead, because dropping a lower bound
    would *widen* the scope (see :func:`get_overbooking_config`).
    """
    from datetime import datetime as _datetime
    if value is None:
        return None
    try:
        return value.strftime("%Y-%m-%d")
    except AttributeError:
        pass
    text = str(value).strip()
    try:
        return _datetime.strptime(text[:10], "%Y-%m-%d").strftime("%Y-%m-%d")
    except (TypeError, ValueError):
        return None


def get_overbooking_config(org_config=None) -> dict:
    """The organization's overbooking policy, with safe, bounded fallbacks.

    Reads the flat ``overbooking_*`` keys of ``appointment_config``.  Scope
    dimensions are returned exactly as configured so the caller can apply them
    (BR §22.3); the *allowance* is always clamped to
    :data:`MAX_OVERBOOKING_ALLOWANCE`, and ``enabled`` is only ever ``True`` when
    the stored value is the boolean ``True`` — a truthy string cannot switch
    overbooking on (''yes'' and 1 are the classic configuration accidents).
    """
    cfg = (org_config or {}).get("appointment_config") or {}
    if not isinstance(cfg, dict):
        # A corrupt block is *disabled*, never an exception: a booking must not
        # answer 500 because an administrator's config went bad (BR §22.1).
        cfg = {}
    enabled = cfg.get("overbooking_enabled", DEFAULT_OVERBOOKING_ENABLED)
    if not isinstance(enabled, bool):
        enabled = DEFAULT_OVERBOOKING_ENABLED
    try:
        allowance = int(cfg.get("overbooking_allowance",
                                DEFAULT_OVERBOOKING_ALLOWANCE))
    except (TypeError, ValueError):
        allowance = DEFAULT_OVERBOOKING_ALLOWANCE
    allowance = min(max(allowance, 1), MAX_OVERBOOKING_ALLOWANCE)
    raw_doctors = cfg.get("overbooking_doctor_ids")
    doctors = ([d for d in raw_doctors if isinstance(d, str) and d.strip()]
               if isinstance(raw_doctors, (list, tuple)) else [])
    branch = cfg.get("overbooking_branch_id")
    branch = branch.strip() if isinstance(branch, str) else ""
    raw_from = cfg.get("overbooking_date_from")
    raw_to = cfg.get("overbooking_date_to")
    date_from, date_to = _iso_day(raw_from), _iso_day(raw_to)
    # A configured but unreadable bound makes the policy invalid rather than
    # open-ended: silently dropping a bound would hand out a wider allowance than
    # an administrator configured, which is the one direction this must never go.
    invalid = bool((raw_from not in (None, "") and date_from is None)
                   or (raw_to not in (None, "") and date_to is None))
    return {"enabled": enabled,
            "allowance": allowance,
            "doctor_ids": sorted(doctors),
            "branch_id": branch,
            "date_from": date_from,
            "date_to": date_to,
            "invalid": invalid,
            "max_allowance": MAX_OVERBOOKING_ALLOWANCE}

#:
#: ``bmdc_required`` — a doctor cannot be **activated** (created as active, or
#: moved from inactive to active) without a BMDC registration number.
#:
#: ``bmdc_verification_required`` — activation additionally needs that
#: registration to have been *verified* by staff.
#:
#: Both default to **False**, and that is deliberate rather than lax.  Every
#: doctor row that existed before this release has ``registration_number``
#: ``NULL``; a default of "required" would have made the first save of each of
#: those doctors a 422, i.e. a silent mass lock-out caused by a deploy.  The
#: enforcement is therefore real but **opt-in per organization**: set
#: ``registration_policy`` in the org config (``PATCH
#: /api/v1/orgs/{id}/registration-policy``) and every activation path enforces
#: it from that point on.  Whether the *platform* default should become
#: "required" is a product decision for the owner, not a migration side effect.
DEFAULT_REGISTRATION_POLICY = {
    "bmdc_required": False,
    "bmdc_verification_required": False,
}


def get_registration_policy(org_config=None) -> dict:
    """Read ``registration_policy`` from the Organization ``config`` JSON.

    Unknown or non-boolean values fall back to :data:`DEFAULT_REGISTRATION_POLICY`
    — a malformed config must never silently disable the BMDC rule.
    """
    cfg = (org_config or {}).get("registration_policy") or {}
    policy = dict(DEFAULT_REGISTRATION_POLICY)
    for key in policy:
        value = cfg.get(key)
        if isinstance(value, bool):
            policy[key] = value
    return policy


# ---------------------------------------------------------------------------
# Doctor mobile-number duplicate policy (BR §9.6–§9.8, MP-17)
# ---------------------------------------------------------------------------
#
# BR §9.6–§9.8 state three things, and the difference between them is the whole
# feature:
#
#   6. default doctor mobile-number uniqueness is within an organization;
#   7. Super Admin may allow duplicate doctor mobile numbers within an
#      organization;
#   8. the same mobile number may exist in different organizations.
#
# §9.8 is not a setting — tenancy settles it.  Every duplicate check in the
# doctor service is scoped by ``organization_id``, so a number registered at one
# facility can never block the same number at another, and this module has no
# say in that.  §9.6 and §9.7 are one switch: **unique by default, duplicates
# only where a platform administrator has allowed them**, stored in the
# organization config JSON the way every other facility policy in this file is:
#
#     {
#       "doctor_mobile_policy": {
#         "allow_duplicate_mobile": false,
#         "updated_at": "...", "updated_by": "..."
#       }
#     }
#
# The fallback is *enforced uniqueness*, and a stored value that is not a
# boolean is ignored rather than coerced: a malformed configuration block must
# never turn a uniqueness rule off.
#
# **Prospective only.**  Flipping the allowance changes no doctor row; it only
# decides whether the next create/update that *would* collide is a 409.  If the
# allowance is withdrawn, numbers that became duplicates while it was on stay in
# place — they are referenced by appointments and by the append-only audit
# trail, so the service does not merge, delete or deactivate doctors to restore
# uniqueness behind the operator's back.

#: The platform default for every organization (BR §9.6: unique within the org).
DEFAULT_DOCTOR_MOBILE_POLICY = {"allow_duplicate_mobile": False}


def get_doctor_mobile_policy(org_config=None) -> dict:
    """Read ``doctor_mobile_policy`` from the Organization ``config`` JSON.

    A missing, unknown or non-boolean value falls back to
    :data:`DEFAULT_DOCTOR_MOBILE_POLICY` — uniqueness stays on unless somebody
    with the authority to do so turned it off.
    """
    if not isinstance(org_config, dict):
        org_config = {}
    block = org_config.get("doctor_mobile_policy")
    if not isinstance(block, dict):
        # A string, list or number here is a corrupt configuration, not a
        # permission: the default (unique) stands.
        block = {}
    policy = dict(DEFAULT_DOCTOR_MOBILE_POLICY)
    value = block.get("allow_duplicate_mobile")
    if isinstance(value, bool):
        policy["allow_duplicate_mobile"] = value
    return policy


def doctor_mobile_must_be_unique(org_config=None) -> bool:
    """Whether a doctor's mobile must be unused *within its organization*.

    The single predicate the doctor service consults on create and update; it
    is deliberately phrased as the *enforcement* question rather than the
    storage question, so a caller cannot accidentally read the raw block and
    forget the default.
    """
    return not get_doctor_mobile_policy(org_config)["allow_duplicate_mobile"]


def merge_doctor_mobile_policy(org_config, updates: dict) -> dict:
    """Return a copy of *org_config* with the doctor-mobile block updated."""
    current = get_doctor_mobile_policy(org_config)
    current.update({k: v for k, v in (updates or {}).items() if v is not None})
    merged = dict(org_config or {})
    merged["doctor_mobile_policy"] = current
    return merged


# ---------------------------------------------------------------------------
# Doctor queue-calling (QUE-006 / DEV-1, owner decision D)
# ---------------------------------------------------------------------------
#
# Calling a patient forward is front-desk work in the role matrix: ``call``
# requires ``queue.manage``, which the ``doctor`` role does not hold and which is
# not delegable.  A doctor-only facility has no front desk, so the product rule
# is that *the doctor calls their own patients* — but only where the
# organisation says so, because in a hospital a doctor calling the queue behind
# the front desk's back would be an operational defect, not a feature.
#
# The setting therefore lives in the organization config JSON:
#
#     {
#       "queue_calling_config": {
#         "doctor_queue_calling_enabled": true,
#         "updated_at": "...", "updated_by": "..."
#       }
#     }
#
# and the *default* depends on whether the organisation is a doctor-only
# facility.  ``organizations.facility_type`` is the only facility
# classification the platform has, so it is what the default is derived from —
# a value the product owner registers below gets the approved default, and
# everything else keeps the safe one (disabled).
#
# A value that is not a boolean is ignored rather than coerced: a malformed
# configuration block must never switch a privilege on.
#
# **Open product requirement (owner decision D).** No doctor-only facility type
# exists in the data today: the column's default is ``"hospital"`` and the only
# other value anywhere in the tree is ``"clinic"`` (tests, seeds).  Neither means
# "one doctor, no front desk" — a clinic can have several doctors and a
# receptionist.  Rather than invent a classifier (counting doctors, testing for
# a receptionist row), the approved set below is empty, so every organisation
# defaults to **disabled** until the product owner names the facility type.  The
# approved default then takes effect by adding one value here; no other code
# changes.

#: Facility types that are doctor-only facilities, and therefore get the
#: approved "doctor queue-calling enabled" default.  Empty pending the product
#: owner's facility-type decision — see the block comment above.
DOCTOR_ONLY_FACILITY_TYPES: tuple[str, ...] = ()

#: The default for every organisation that is not a doctor-only facility.
DOCTOR_QUEUE_CALLING_DEFAULT = False


def doctor_queue_calling_default(facility_type=None) -> bool:
    """The approved default for an organisation of *facility_type*."""
    value = facility_type if isinstance(facility_type, str) else ""
    if value.strip().lower() in DOCTOR_ONLY_FACILITY_TYPES:
        return True
    return DOCTOR_QUEUE_CALLING_DEFAULT


def get_queue_calling_config(org_config=None, facility_type=None) -> dict:
    """Read the effective doctor queue-calling policy for one organisation.

    ``doctor_queue_calling_enabled`` is the value enforcement uses: the stored
    override when it is a boolean, otherwise the facility-type default.
    ``default_doctor_queue_calling_enabled`` is returned alongside it so an
    administrator can see *why* the current value is what it is.
    """
    cfg = (org_config or {}).get("queue_calling_config") or {}
    default = doctor_queue_calling_default(facility_type)
    stored = cfg.get("doctor_queue_calling_enabled")
    enabled = stored if isinstance(stored, bool) else default
    return {
        "doctor_queue_calling_enabled": enabled,
        "default_doctor_queue_calling_enabled": default,
        "facility_type": (facility_type or "") if isinstance(facility_type, str)
        else "",
    }


def merge_queue_calling_config(org_config, updates: dict) -> dict:
    """Return a copy of *org_config* with the queue-calling block updated."""
    merged = dict(org_config or {})
    block = dict(merged.get("queue_calling_config") or {})
    block.update({k: v for k, v in (updates or {}).items() if v is not None})
    merged["queue_calling_config"] = block
    return merged


# ---------------------------------------------------------------------------
# Doctor name in queue announcements (product owner decision, 2026-11-30)
# ---------------------------------------------------------------------------
#
# The owner-approved feature **Include Doctor's Name in Queue Announcements**
# supersedes the earlier restriction that deliberately kept doctors' names out of
# the announcement (recorded as OD-3 / ANN-007 in the QUE-006 document set; the
# supersession record is appended to
# ``docs/architecture/AMSDP_QUE-006_Local_Audio_Announcement_Architecture_and_Implementation_Plan_V1.0.md``).
#
# Two storage scopes, one resolver, no new table:
#
# ``organizations.config``
#
#     {
#       "doctor_name_announcement_config": {
#         "organization": true,                 # Organization Admin's value
#         "organization_updated_at": "...", "organization_updated_by": "...",
#         "platform": false,                    # AMSDP Admin's org-level policy
#         "platform_updated_at": "...", "platform_updated_by": "..."
#       }
#     }
#
# ``branches.config``
#
#     {"doctor_name_announcement_config": {"include_doctor_name": true,
#                                          "updated_at": "...", "updated_by": "..."}}
#
# **Why two slots and not one field.** The requirement is that an Organization
# Admin's explicit decision "must not be silently overwritten by an AMSDP Admin
# configuration". One field would make the last writer win, which is exactly the
# silent overwrite the requirement forbids. Each authority therefore owns its own
# slot, the Organization Admin's slot is consulted first, and both are kept so the
# administration screen can say which one is in force and who set it.
#
# **Why an absent branch value means "inherit".** A branch block *without*
# ``include_doctor_name`` is an inherited branch, which is a different state from
# an explicit ``false``. Storing ``None``/``"inherit"`` in the same field collapses
# those two states, so absence is the only inherited representation and a stored
# value is always a real boolean.
#
# A value that is not a boolean is ignored rather than coerced: a malformed block
# must never switch a spoken identity on. The safe default is **disabled**, so an
# existing installation never starts announcing doctors' names because of an
# upgrade (requirement 7).

#: Organization ``config`` key for the two organization-scope slots.
DOCTOR_NAME_ANNOUNCEMENT_CONFIG_KEY = "doctor_name_announcement_config"

#: The safe default: an organization that configured nothing does not speak names.
DOCTOR_NAME_ANNOUNCEMENT_DEFAULT = False

#: Branch value meaning "no explicit override — follow the organization".
DOCTOR_NAME_ANNOUNCEMENT_INHERIT = "inherit"

#: The authority that set an organization-scope value.
DOCTOR_NAME_ANNOUNCEMENT_ORGANIZATION = "organization"   # Organization Admin
DOCTOR_NAME_ANNOUNCEMENT_PLATFORM = "platform"           # AMSDP Admin


def _bool_or_none(value):
    """A stored value, but only when it really is a boolean."""
    return value if isinstance(value, bool) else None


def _text_or_empty(value):
    return value if isinstance(value, str) else ""


def _config_block(config) -> dict:
    """The doctor-name block of an organization or branch ``config`` JSON."""
    block = (config or {}).get(DOCTOR_NAME_ANNOUNCEMENT_CONFIG_KEY)
    return block if isinstance(block, dict) else {}


def doctor_name_announcement_org_effective(org_config=None):
    """The organization-scope value in force, ignoring branches.

    Returns ``(value, source)`` where *source* is ``"organization"`` (the
    Organization Admin's own setting), ``"platform"`` (the AMSDP Admin's policy
    for this organization) or ``"default"`` (nothing configured → disabled).
    """
    block = _config_block(org_config)
    organization = _bool_or_none(block.get(DOCTOR_NAME_ANNOUNCEMENT_ORGANIZATION))
    if organization is not None:
        return organization, DOCTOR_NAME_ANNOUNCEMENT_ORGANIZATION
    platform = _bool_or_none(block.get(DOCTOR_NAME_ANNOUNCEMENT_PLATFORM))
    if platform is not None:
        return platform, DOCTOR_NAME_ANNOUNCEMENT_PLATFORM
    return DOCTOR_NAME_ANNOUNCEMENT_DEFAULT, "default"


def get_doctor_name_announcement_config(org_config=None,
                                        branch_config=None) -> dict:
    """Resolve the effective doctor-name announcement policy.

    Precedence (requirement 2.3), highest first:

    1. an explicit branch value — it stays effective when the organization value
       later changes;
    2. the Organization Admin's organization-wide value;
    3. the AMSDP Admin's organization-level policy;
    4. the safe default, **disabled**.

    ``include_doctor_name`` is the value announcement generation uses. The rest of
    the mapping is explanatory, so an administrator can see *why* the current value
    is what it is — and, for an inherited branch, that it follows the organization
    when the organization value changes.
    """
    org_value, org_source = doctor_name_announcement_org_effective(org_config)
    block = _config_block(branch_config)
    branch_value = _bool_or_none(block.get("include_doctor_name"))

    if branch_value is not None:
        effective, source = branch_value, "branch"
    else:
        effective, source = org_value, org_source

    org_block = _config_block(org_config)
    return {
        "include_doctor_name": bool(effective),
        "source": source,
        "default_include_doctor_name": DOCTOR_NAME_ANNOUNCEMENT_DEFAULT,
        # The organization-scope value a branch without an override inherits.
        "organization_include_doctor_name": bool(org_value),
        "organization_source": org_source,
        "organization": {
            "value": _bool_or_none(
                org_block.get(DOCTOR_NAME_ANNOUNCEMENT_ORGANIZATION)),
            "updated_at": _text_or_empty(
                org_block.get("organization_updated_at")),
            "updated_by": _text_or_empty(
                org_block.get("organization_updated_by")),
        },
        "platform": {
            "value": _bool_or_none(
                org_block.get(DOCTOR_NAME_ANNOUNCEMENT_PLATFORM)),
            "updated_at": _text_or_empty(
                org_block.get("platform_updated_at")),
            "updated_by": _text_or_empty(
                org_block.get("platform_updated_by")),
        },
        # ``inherit`` is its own state — never collapsed into ``disabled``.
        "branch_value": (DOCTOR_NAME_ANNOUNCEMENT_INHERIT
                         if branch_value is None
                         else ("enabled" if branch_value else "disabled")),
        "branch_overrides_organization": branch_value is not None,
    }


def merge_doctor_name_announcement_config(config, value, *, scope, actor=None,
                                          at=None) -> dict:
    """Return a copy of a ``config`` JSON with one doctor-name slot written.

    *scope* is ``"organization"`` or ``"platform"`` for an organization config, or
    ``"branch"`` for a branch config.  ``value=None`` clears that scope — the
    explicit "no decision" state, which is what an Organization Admin returns to
    when they hand the decision back to the AMSDP Admin's policy (organization
    scope), and what a branch returns to when it inherits again (branch scope).

    Nothing outside the named scope is touched, which is what makes an
    Organization Admin's decision survive a later AMSDP Admin write.
    """
    merged = dict(config or {})
    block = dict(merged.get(DOCTOR_NAME_ANNOUNCEMENT_CONFIG_KEY) or {})

    if scope == "branch":
        if value is None:
            block.pop("include_doctor_name", None)
        else:
            block["include_doctor_name"] = bool(value)
        block["updated_at"] = at or ""
        block["updated_by"] = actor or ""
    elif scope in (DOCTOR_NAME_ANNOUNCEMENT_ORGANIZATION,
                   DOCTOR_NAME_ANNOUNCEMENT_PLATFORM):
        if value is None:
            block.pop(scope, None)
            block.pop(f"{scope}_updated_at", None)
            block.pop(f"{scope}_updated_by", None)
        else:
            block[scope] = bool(value)
            block[f"{scope}_updated_at"] = at or ""
            block[f"{scope}_updated_by"] = actor or ""
    else:
        raise ValueError(f"unknown doctor-name announcement scope {scope!r}")

    if block:
        merged[DOCTOR_NAME_ANNOUNCEMENT_CONFIG_KEY] = block
    else:
        merged.pop(DOCTOR_NAME_ANNOUNCEMENT_CONFIG_KEY, None)
    return merged


# ---------------------------------------------------------------------------
# Reception — optional per organisation (VS-05, POB-05)
# ---------------------------------------------------------------------------
# `POB-05` makes the receptionist an **optional** role: an organisation may
# hold zero receptionist accounts and no branch is invalid without one.
# VS-05 criterion 1 carries the other half of "optional": an organisation may
# **disable reception**, and then the receptionist capability is refused
# server-side for that organisation (``common.auth.AuthContext.has_capability``)
# and the UI does not offer it.
#
# Stored on the existing ``organizations.config`` JSON — no new table, no
# migration, the same mechanism every other tenant setting uses:
#
#     { "reception": { "enabled": false, "updated_at": "...", "updated_by": "..." } }
#
# The default is **enabled**: every existing tenant already has receptionist
# accounts and existing behaviour must not be withdrawn by a missing key.
# Disabling is the explicit administrative act; it is prospective only and
# touches no staff row, assignment or history (an existing receptionist simply
# holds no capability while it is off).

#: The key inside ``organizations.config``.
RECEPTION_CONFIG_KEY = "reception"

#: The default when the organisation has never set the block.
DEFAULT_RECEPTION_CONFIG = {"enabled": True}


def get_reception_config(org_config=None) -> dict:
    """Read the reception block; malformed or missing values resolve to the default."""
    if not isinstance(org_config, dict):
        org_config = {}
    block = org_config.get(RECEPTION_CONFIG_KEY)
    if not isinstance(block, dict):
        block = {}
    config = dict(DEFAULT_RECEPTION_CONFIG)
    value = block.get("enabled")
    if isinstance(value, bool):
        config["enabled"] = value
    return config


def reception_enabled(org_config=None) -> bool:
    """Whether receptionist capabilities are in force for this organisation."""
    return bool(get_reception_config(org_config)["enabled"])


def merge_reception_config(org_config, updates: dict) -> dict:
    """Return a copy of *org_config* with the reception block updated."""
    current = get_reception_config(org_config)
    for key, value in (updates or {}).items():
        if key == "enabled" and isinstance(value, bool):
            current[key] = value
    merged = dict(org_config or {})
    merged[RECEPTION_CONFIG_KEY] = current
    return merged




