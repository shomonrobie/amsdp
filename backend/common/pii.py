"""One definition of "this payload names a patient" (W3.2 / W3.3).

Two surfaces of this platform are handed to people outside the building: the
printed token slip (:mod:`queuing.slip`) and the public patient tracking page
(``appointment/tracking.py``). Both are built from a queue entry that *does* know
who the patient is, so "no patient data on the paper and no patient data in the
JSON" has to be a property the code enforces rather than a comment a reviewer
trusts.

The rule here is deliberately narrow and exact-key: a payload is checked by the
**names of its keys**, not by guessing at values. ``doctor_name`` and
``branch_name`` name staff and a facility, not a patient, so they are allowed;
anything called ``name``, ``patient_id``, ``mobile``, ``nid`` and so on is not.
A node named ``identity`` is exempt, because that is where a payload declares
that it carries no identity at all.

This is a *backstop*, not the primary control. The primary control is that the
builders are never given a ``Patient`` row in the first place.
"""

#: Key names that would put a patient on a printed slip or a public response.
PATIENT_IDENTITY_KEYS = frozenset({
    "patient", "patient_id", "patient_name", "patient_mobile", "patient_phone",
    "patient_dob", "patient_address", "name", "mobile", "phone", "address",
    "date_of_birth", "dob", "nid", "national_id", "guardian",
    "guardian_name", "guardian_mobile", "sex", "gender",
})

#: Nodes exempt from the scan, because they exist to state the opposite.
EXEMPT_NODES = ("identity",)

#: Nodes whose ``name`` is a staff, facility or organization name. The tracking
#: page has always published ``{"doctor": {"name": ...}}``; a bare ``name`` is
#: only exempt *inside* one of these nodes, so a ``name`` anywhere else - a
#: patient's, for instance - is still caught.
STAFF_OR_FACILITY_NODES = frozenset({
    "doctor", "branch", "organization", "clinic", "floor", "department",
    "room", "specialty", "facility",
})


def identity_leaks(payload, forbid=None, exempt=EXEMPT_NODES,
                   _path: str = "", _inside_exempt: bool = False) -> list:
    """Key paths in *payload* that would identify a patient.

    Returns ``[]`` for a clean payload. Any non-empty result is a defect: the
    slip and the tracking page both refuse to emit a payload that fails this.
    """
    forbidden = PATIENT_IDENTITY_KEYS if forbid is None else forbid
    parent = _path.rsplit(".", 1)[-1] if _path else ""
    found = []
    if isinstance(payload, dict):
        for key, value in payload.items():
            path = f"{_path}.{key}" if _path else str(key)
            inside = _inside_exempt or str(key) in exempt
            allowed_name = (str(key) == "name"
                            and parent in STAFF_OR_FACILITY_NODES)
            if not inside and not allowed_name and str(key).lower() in forbidden:
                found.append(path)
            found.extend(identity_leaks(value, forbidden, exempt, path, inside))
    elif isinstance(payload, (list, tuple)):
        for index, item in enumerate(payload):
            found.extend(identity_leaks(item, forbidden, exempt,
                                        f"{_path}[{index}]", _inside_exempt))
    return found
