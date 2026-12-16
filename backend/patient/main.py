"""AMSDP Patient Service — BR §10–§11, PostgreSQL-backed.

Org-scoped patient records shared across branches within an org.

**Q-1 / MP-44 — one operational day, and it is the facility's.**  This service
used to answer "today" twice, from the *server's* clock: the date-of-birth
future check (``datetime.now().date()``) and the age calculation
(``date.today()``).  Both now come from :func:`common.timeutil.operational_today`,
which reads ``organizations.timezone`` (BR §8) and therefore agrees with the
queue board, the dashboard and the display.  On a host that is not the facility's
time zone the old code answered a different day: at 02:00 Dhaka on a UTC host a
newborn's date of birth was rejected as "in the future", and every patient's age
was a day stale between the two midnights.  The day is now read **once per
request** and threaded down, so the list endpoint does not run one organization
lookup per patient.
"""

from fastapi import FastAPI, HTTPException, Query, Depends
from pydantic import BaseModel
from typing import Optional

from common.database import SessionFactory
from common.models import Appointment, Patient
from common.auth import AuthContext, require_permission
from common.health import install_health
from common.denial_audit import install_denial_audit
from common.timeutil import operational_today

app = FastAPI(title="AMSDP Patient Service")
install_health(app, "patient")
# Q-2: every 403/404/422 answered by this service is written to the audit trail.
install_denial_audit(app, "patient")

# VS-08 — patient accounts, organisation setting and the patient plane.
try:
    from .accounts import router as patient_accounts_router
    from .self_service import router as self_service_router
    from .verification import router as verification_router
except ImportError:
    from accounts import router as patient_accounts_router
    from self_service import router as self_service_router
    from verification import router as verification_router
app.include_router(patient_accounts_router)
app.include_router(self_service_router)
# VS-12 — provider-independent contact verification (Architecture §I.3).
# The startup coherence check runs here, once: a misconfigured verification
# channel refuses to start rather than failing per request.  The default
# (`disabled`) is coherent and starts.
from common.verification import assert_channel_coherent  # noqa: E402
assert_channel_coherent()
app.include_router(verification_router)

#: Sortable patient columns, by the name the API accepts.
#:
#: A closed mapping rather than a column name from the query string: the sort key
#: shapes SQL, so an unknown one is a **422** (never a silently different order),
#: and no request can reach a column that is not listed here.
PATIENT_SORT_COLUMNS = {
    "created": Patient.created_at,
    "name": Patient.name,
    "mobile": Patient.mobile,
}


def _scope_patients(session, auth: AuthContext, query):
    """Confine a patient read to the patients this caller may see.

    **Organization scope** (BR §6.1/§10.8): patient records are shared across the
    branches of one organization, so every query is filtered to the token's
    ``organization_id`` — that part predates this function.

    **Doctor scope** (DR-SCOPE-01, BR §7.4/§7.5/§8.5): a doctor's patient
    relationship is not a column on ``patients`` — the model has no
    ``doctor_id`` and none was invented.  It is the *only* relationship the data
    model already records: a patient is "this doctor's patient" because an
    appointment links them.  So a doctor (and an assistant, for the doctor(s) they
    are assigned to) sees exactly the patients who have an appointment with one of
    their assigned doctors, and nobody else's.

    Three states, matching :meth:`common.auth.AuthContext.doctor_scope`:
    no confinement (front desk, administrators) leaves the organization-wide
    directory intact — it is what registration, duplicate-warning and booking
    need; an empty assignment is a **403** (fail closed, never a fallback to the
    directory); a non-empty one filters to those doctors' patients.
    """
    query = query.filter(Patient.organization_id == auth.organization_id)
    scope = auth.doctor_scope()
    if scope is None:
        return query
    if not scope:
        raise HTTPException(403, "doctor scope required")
    linked = session.query(Appointment.patient_id).filter(
        Appointment.organization_id == auth.organization_id,
        Appointment.doctor_id.in_(scope),
    )
    return query.filter(Patient.id.in_(linked))



class PatientCreate(BaseModel):
    organization_id: str = ""
    name: str
    mobile: str
    date_of_birth: Optional[str] = None
    age: Optional[int] = None
    sex: Optional[str] = None
    address: Optional[str] = None

class PatientUpdate(BaseModel):
    name: Optional[str] = None
    mobile: Optional[str] = None
    address: Optional[str] = None
    date_of_birth: Optional[str] = None
    age: Optional[int] = None
    sex: Optional[str] = None


def _validate_dob(date_of_birth: Optional[str], today=None):
    """Validate an optional YYYY-MM-DD date of birth. Returns '' or normalized value.

    ``today`` is the *facility's* operational day (Q-1/MP-44).  Callers that
    already hold a session pass it in so the day is read once per request; when
    it is omitted the helper resolves it from the facility zone without touching
    the database — never from the host clock.
    """
    from datetime import datetime as _dt
    if date_of_birth is None or date_of_birth == "":
        return ""
    raw = str(date_of_birth).strip()
    try:
        d = _dt.strptime(raw, "%Y-%m-%d").date()
    except ValueError:
        raise HTTPException(422, "date_of_birth must be in YYYY-MM-DD format")
    if d > (today or operational_today()):
        raise HTTPException(422, "date_of_birth cannot be in the future")
    return raw



def _validate_reported_age(age: Optional[int]):
    """Validate an optional reported age (0..150)."""
    if age is None:
        return None
    try:
        v = int(age)
    except (TypeError, ValueError):
        raise HTTPException(422, "age must be a whole number")
    if v < 0 or v > 150:
        raise HTTPException(422, "age must be between 0 and 150")
    return v


def _age_from_dob(date_of_birth: Optional[str], today=None):
    """Compute current age in years from a YYYY-MM-DD DOB (None if unavailable).

    The result never fabricates a DOB — it only ever reads one.  ``today`` is the
    facility's operational day (Q-1/MP-44); see :func:`_validate_dob`.
    """
    if not date_of_birth:
        return None
    from datetime import datetime
    try:
        dob = datetime.strptime(str(date_of_birth), "%Y-%m-%d").date()
    except ValueError:
        return None
    today = today or operational_today()
    years = today.year - dob.year
    if (today.month, today.day) < (dob.month, dob.day):
        years -= 1
    return max(years, 0)


def _patient_to_dict(p, today=None):
    dob = p.date_of_birth or ""
    age_from_dob = _age_from_dob(dob, today)
    # DOB-derived age is authoritative whenever a DOB exists; otherwise the
    # staff-reported age is shown. Neither is ever fabricated.
    if dob:
        age_source = "dob"
    elif p.age is not None:
        age_source = "reported"
    else:
        age_source = ""
    return {
        "id": p.id, "organization_id": p.organization_id,
        "name": p.name, "mobile": p.mobile,
        "date_of_birth": dob,
        "age": p.age,                 # reported age only (raw)
        "age_from_dob": age_from_dob, # computed from DOB (authoritative when dob set)
        "age_source": age_source,     # 'dob' | 'reported' | ''
        "sex": p.sex or "", "address": p.address or "",
        "status": p.status or "active",
        "created_at": str(p.created_at) if p.created_at else "",
    }


@app.post("/api/v1/patients", status_code=201)
def register_patient(
    data: PatientCreate,
    auth: AuthContext = Depends(require_permission("patient.create")),
):
    if not data.name.strip() or not data.mobile.strip():
        raise HTTPException(422, "name and mobile are required")
    import uuid
    session = SessionFactory()
    try:
        # Q-1/MP-44: one facility-day read per request, used by both validators.
        facility_today = operational_today(session, auth.organization_id)
        dob = _validate_dob(data.date_of_birth, facility_today)
        age = _validate_reported_age(data.age)
        patient = Patient(
            id=str(uuid.uuid4()),
            organization_id=auth.organization_id,
            name=data.name.strip(),
            mobile=data.mobile.strip(),
            date_of_birth=dob or None,
            age=age,
            sex=data.sex, address=data.address,
        )
        session.add(patient)
        session.commit()
        # Check duplicates
        dupes = session.query(Patient).filter(
            Patient.organization_id == auth.organization_id,
            Patient.mobile == data.mobile.strip(),
            Patient.id != patient.id,
        ).all()
        return {
            "patient": _patient_to_dict(patient, facility_today),
            "duplicates": [{"patient_id": d.id, "name": d.name, "mobile": d.mobile}
                          for d in dupes],
        }
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


@app.get("/api/v1/patients")
def search_patients(
    q: str = Query(""),
    name: str = Query(""), mobile: str = Query(""),
    sort: str = Query("created"), order: str = Query("desc"),
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    auth: AuthContext = Depends(require_permission("patient.read")),
):
    """One page of the patient directory, inside the caller's scope.

    **Server-side paging, sorting and filtering (DR-SCOPE-01).**  Before this, the
    screen fetched 50 rows and the endpoint offered only ``q`` and a page number
    with no order, so "sort by name" or "filter by mobile" could only have been
    done in the browser — which would have meant downloading the organization's
    patient list to the client.  The three filters are independent and additive,
    the sort is a closed set (:data:`PATIENT_SORT_COLUMNS`) and an unknown one is
    a **422**, and every query runs through :func:`_scope_patients` *before* any
    caller-supplied filter, so pagination can never page into another tenant's or
    another doctor's rows.

    ``q`` keeps its old meaning (a name or mobile substring) because the booking
    search box uses it; ``name`` and ``mobile`` are the table's own column
    filters, so a receptionist can narrow one field without the other.
    """
    if sort not in PATIENT_SORT_COLUMNS:
        raise HTTPException(
            422, "invalid sort, use one of " + ", ".join(sorted(PATIENT_SORT_COLUMNS)))
    order = (order or "").lower()
    if order not in ("asc", "desc"):
        raise HTTPException(422, "invalid order, use asc or desc")
    session = SessionFactory()
    try:
        query = _scope_patients(session, auth, session.query(Patient))
        term = (q or "").strip()
        if term:
            query = query.filter(
                (Patient.name.ilike(f"%{term}%")) | (Patient.mobile.contains(term)))
        if (name or "").strip():
            query = query.filter(Patient.name.ilike(f"%{name.strip()}%"))
        if (mobile or "").strip():
            # Digits only, so "017-0000" and "0170000" agree — the same rule the
            # appointment search applies to a phone number.
            digits = "".join(ch for ch in mobile if ch.isdigit())
            query = query.filter(Patient.mobile.contains(digits or mobile.strip()))
        total = query.count()
        column = PATIENT_SORT_COLUMNS[sort]
        ordering = [(column.desc() if order == "desc" else column.asc())]
        # Stable tie-break: the id, so two rows with the same name cannot swap
        # places between pages and make one of them disappear from the pager.
        ordering.append(Patient.id.asc())
        items = query.order_by(*ordering).offset(
            (page-1)*limit).limit(limit).all()
        # Q-1/MP-44: one facility-day read for the whole page, not one per row.
        facility_today = operational_today(session, auth.organization_id)
        return {
            "items": [_patient_to_dict(p, facility_today) for p in items],
            "total": total, "page": page, "limit": limit,
            "pages": (total + limit - 1) // limit if total else 0,
            "sort": sort, "order": order,
        }
    finally:
        session.close()


@app.get("/api/v1/patients/{patient_id}")
def get_patient(
    patient_id: str,
    auth: AuthContext = Depends(require_permission("patient.read")),
):
    """One patient, inside the caller's organization *and* doctor scope.

    DR-SCOPE-01: the doctor scope is applied to the single-record read as well, so
    a doctor cannot reach another doctor's patient by pasting an identifier into
    the URL.  An out-of-scope row is a non-disclosing **404** — the same answer an
    unknown id gets (``.clinerules`` §3).
    """
    session = SessionFactory()
    try:
        patient = _scope_patients(session, auth, session.query(Patient)).filter(
            Patient.id == patient_id,
        ).first()
        if not patient:
            raise HTTPException(404)
        return _patient_to_dict(
            patient, operational_today(session, auth.organization_id))
    finally:
        session.close()


@app.patch("/api/v1/patients/{patient_id}")
def update_patient(
    patient_id: str, data: PatientUpdate,
    auth: AuthContext = Depends(require_permission("patient.update")),
):
    session = SessionFactory()
    try:
        patient = session.query(Patient).filter(
            Patient.id == patient_id,
            Patient.organization_id == auth.organization_id,
        ).first()
        if not patient:
            raise HTTPException(404)
        if data.name: patient.name = data.name.strip()
        if data.mobile: patient.mobile = data.mobile.strip()
        if data.address: patient.address = data.address.strip()
        # Q-1/MP-44: the facility's day, read once, used by the check and the age.
        facility_today = operational_today(session, auth.organization_id)
        if data.date_of_birth is not None:
            patient.date_of_birth = _validate_dob(
                data.date_of_birth, facility_today) or None
        if data.age is not None:
            patient.age = _validate_reported_age(data.age)
        if data.sex is not None: patient.sex = data.sex
        session.commit()
        return _patient_to_dict(patient, facility_today)
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()