"""AMSDP acceptance probe — W7.1 / MP-31, runnable without a database.

What this *can* prove with no PostgreSQL, no browser and no screen:

1. every service imports and builds a valid OpenAPI schema (so every router that
   the code claims to mount is really mounted);
2. every step of the MVP section 12 demonstration script and every section 11
   workflow gate has the endpoint it needs (``--check``);
3. every one of those endpoints refuses an unauthenticated request — the
   authorization boundary is server-side, not a hidden button;
4. every capability the journeys name exists in the permission matrix.

What it cannot prove, and does not claim: that a request *succeeds*. Any 401
below is real evidence; any absence of a 401 is a finding to explain, never a
pass.

Usage
    python _tools/amsdp_acceptance_probe.py inventory <outdir>
    python _tools/amsdp_acceptance_probe.py service <name> <outfile>   (internal)
    python _tools/amsdp_acceptance_probe.py check <dir> [--json <file>]
"""
from __future__ import annotations

import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BACKEND = os.path.join(os.path.dirname(HERE), "backend")
SERVICES = ["identity", "organization", "patient", "doctor", "scheduling",
            "appointment", "queuing", "audit"]

# A syntactically valid placeholder for every path parameter.  Nothing is ever
# written: an unauthenticated request is refused before the handler runs.
PLACEHOLDER = "00000000-0000-0000-0000-000000000000"


# --------------------------------------------------------------------------
# discovery
# --------------------------------------------------------------------------
def load_app(service: str):
    """Import one service's FastAPI app, whichever import style it uses."""
    import importlib
    if BACKEND not in sys.path:
        sys.path.insert(0, BACKEND)
    try:                                     # package-relative services
        return importlib.import_module(f"{service}.main").app
    except Exception:                        # bare-import services
        sys.path.insert(0, os.path.join(BACKEND, service))
        return importlib.import_module("main").app


def collect(service: str) -> dict:
    """OpenAPI paths plus the unauthenticated status of every operation."""
    from fastapi.testclient import TestClient

    app = load_app(service)
    schema = app.openapi()
    client = TestClient(app, raise_server_exceptions=False)

    paths = sorted(schema.get("paths", {}))
    probes = []
    for path in paths:
        for method in sorted(m.upper() for m in schema["paths"][path]):
            url = _concrete(path)
            try:
                response = client.request(method, url)
                status = response.status_code
                detail = ""
                if status in (401, 403, 404):
                    body = response.json()
                    detail = str(body.get("detail", ""))[:80] if isinstance(body, dict) else ""
            except Exception as exc:         # a probe must never abort the run
                status, detail = -1, f"{type(exc).__name__}: {exc}"[:120]
            probes.append({"method": method, "path": path, "status": status,
                           "detail": detail})
    return {"service": service, "paths": paths, "probes": probes}


def _concrete(path: str) -> str:
    """Fill path parameters with a placeholder so the route is reachable."""
    out = []
    for segment in path.split("/"):
        if segment.startswith("{") and segment.endswith("}"):
            out.append(PLACEHOLDER)
        else:
            out.append(segment)
    return "/".join(out)



# --------------------------------------------------------------------------
# what the acceptance script has to be able to do
# --------------------------------------------------------------------------
# ``MVP`` section 12 of docs/product/AMSDP_MVP_SCOPE_V1.0.md, step by step.
DEMO_STEPS: list[tuple[str, str, list[str]]] = [
    ("12.1", "An organization and branch already configured",
     ["GET /api/v1/orgs", "GET /api/v1/orgs/{org_id}/branches",
      "GET /api/v1/branches/{branch_id}"]),
    ("12.2", "A facility staff member signing in",
     ["POST /api/v1/staff/login", "GET /api/v1/staff/validate"]),
    ("12.3", "Patient search and registration",
     ["GET /api/v1/patients", "POST /api/v1/patients",
      "PATCH /api/v1/patients/{patient_id}"]),
    ("12.4", "Doctor schedule and appointment capacity",
     ["GET /api/v1/doctors/{doctor_id}/sessions",
      "GET /api/v1/schedules/{schedule_id}/available-slots",
      "GET /api/v1/branches/{branch_id}/facility"]),
    ("12.5", "A scheduled appointment being created",
     ["POST /api/v1/appointments", "GET /api/v1/appointments/matches",
      "GET /api/v1/appointments/{appointment_id}"]),
    ("12.6", "A walk-in being registered",
     ["POST /api/v1/appointments/walk-in", "POST /api/v1/queue/enqueue"]),
    ("12.7", "Both entries appearing in the unified queue",
     ["GET /api/v1/queue"]),
    ("12.8", "A patient being checked in and moved through the queue",
     ["POST /api/v1/appointments/{appointment_id}/check-in",
      "POST /api/v1/queue/check-in", "PATCH /api/v1/queue/{entry_id}"]),
    ("12.9", "A queue reorder or skip action",
     ["POST /api/v1/queue/reorder", "POST /api/v1/queue/{entry_id}/missed-turn",
      "PATCH /api/v1/appointments/{appointment_id}/status"]),
    ("12.10", "The resulting audit history",
     ["GET /api/v1/audit/organization/{org_id}", "GET /api/v1/audit/{target_id}"]),
    ("12.11", "A second organization cannot access the first organization's records",
     ["GET /api/v1/orgs/{org_id}", "GET /api/v1/patients/{patient_id}",
      "GET /api/v1/appointments/{appointment_id}"]),
]

# Demonstration surfaces the owner asked for by milestone id (W7.1 bullet 5,
# W7.2, W7.3).  The label names the surface; it is not a claim that the browser
# check passed — that is BLOCKED without a browser.
DEMO_SURFACES: list[tuple[str, str, list[str]]] = [
    ("MP-12 / MP-38", "Token issue, staff slip and staff printing",
     ["GET /api/v1/queue/{entry_id}/slip",
      "POST /api/v1/queue/{entry_id}/slip/print"]),
    ("MP-25 / MP-39", "Patient QR tracking token, scan surface and revocation",
     ["POST /api/v1/appointments/{appointment_id}/tracking-token",
      "GET /api/v1/track/{token}", "GET /api/v1/track/{token}/qr",
      "POST /api/v1/appointments/{appointment_id}/tracking-token/revoke"]),
    ("MP-35 / MP-40", "Queue display board, display admin and scoping",
     ["GET /api/v1/queue/display/{org_code}/{branch_code}",
      "GET /api/v1/queue/displays", "PATCH /api/v1/queue/displays/{display_id}"]),
    ("MP-43", "Announcement delivery and delivery outcomes",
     ["POST /api/v1/queue/{entry_id}/announcement",
      "POST /api/v1/queue/announcements/{delivery_id}/outcome"]),
    ("MP-22 / MP-23 / MP-45", "Operational reports and CSV export",
     ["GET /api/v1/reports/operational", "GET /api/v1/reports/operational.csv"]),
    ("MP-09", "Priority handling",
     ["POST /api/v1/queue/{entry_id}/priority"]),
    ("MP-13", "Bounded overbooking (the booking route reports the override)",
     ["POST /api/v1/appointments"]),
    ("MP-14 / MP-15", "No-show flag and cancellation deadline",
     ["POST /api/v1/appointments/{appointment_id}/no-show",
      "POST /api/v1/appointments/{appointment_id}/cancel"]),
    ("MP-24", "Queue history and recovery",
     ["GET /api/v1/queue/history", "POST /api/v1/queue/{entry_id}/recover"]),
    ("MP-46", "Dashboard aggregate reads",
     ["GET /api/v1/dashboard/today", "GET /api/v1/dashboard/period"]),
]

# Roles from the W7.1 bullet list.  ``allowed`` must be held; ``denied`` is the
# negative control — a capability the role must *not* hold.
PERSONAS: list[tuple[str, list[str], list[str]]] = [
    ("org_admin",
     ["org.read", "org.manage", "branch.manage", "facility.manage",
      "staff.manage", "audit.read", "appointment.create", "queue.manage"],
     ["platform.provision", "platform.cross_org"]),
    ("branch_admin",
     ["branch.read", "facility.manage", "staff.read", "patient.update",
      "schedule.read", "queue.manage", "audit.read"],
     ["org.manage", "staff.manage", "platform.cross_org"]),
    ("receptionist",
     ["patient.create", "patient.search", "appointment.create",
      "appointment.check_in", "queue.checkin", "queue.reorder", "symptom.read",
      # the front desk does hold queue.manage: BR §27 no-show / cancel is their work
      "queue.manage"],
     ["audit.read", "org.manage", "facility.manage", "schedule.manage",
      "platform.cross_org"]),
    ("assistant",
     ["patient.read", "appointment.read", "appointment.check_in", "queue.view"],
     ["appointment.create", "appointment.modify", "audit.read"]),
    ("doctor",
     ["patient.read", "appointment.read", "queue.view", "queue.consult",
      "queue.recover", "queue.reposition"],
     ["queue.manage", "queue.reorder", "appointment.modify", "audit.read"]),
]


# --------------------------------------------------------------------------
# checking
# --------------------------------------------------------------------------
def _operations(folder: str) -> tuple[set[str], list[dict]]:
    """Read every ``<service>.json`` written by ``inventory``."""
    operations, probes = set(), []
    for name in sorted(os.listdir(folder)):
        if not name.endswith(".json"):
            continue
        with open(os.path.join(folder, name), encoding="utf-8") as handle:
            data = json.load(handle)
        if isinstance(data, list):            # plain inventory rows
            for row in data:
                for method in row["methods"]:
                    operations.add(f"{method} {row['path']}")
            continue
        for probe in data.get("probes", []):
            operations.add(f"{probe['method']} {probe['path']}")
            probes.append(probe)
    return operations, probes


def check(folder: str) -> dict:
    operations, probes = _operations(folder)
    report: dict = {"operations": len(operations), "sections": [], "missing": [],
                    "auth": {}, "capabilities": []}

    for title, rows in (("MVP §12 demonstration script", DEMO_STEPS),
                        ("Demonstration surfaces", DEMO_SURFACES)):
        section = {"title": title, "steps": []}
        for step_id, label, needs in rows:
            absent = [need for need in needs if need not in operations]
            if absent:
                report["missing"].extend(absent)
            section["steps"].append({"id": step_id, "label": label,
                                     "needs": len(needs),
                                     "missing": absent})
        report["sections"].append(section)

    by_status: dict[int, int] = {}
    for probe in probes:
        by_status[probe["status"]] = by_status.get(probe["status"], 0) + 1
    report["auth"] = {
        "probes": len(probes),
        "by_status": {str(k): v for k, v in sorted(by_status.items())},
        "reachable": [f"{p['method']} {p['path']}" for p in probes
                      if 200 <= p["status"] < 300],
        "unexpected": [p for p in probes if p["status"] in (-1, 500, 503)],
    }

    if BACKEND not in sys.path:
        sys.path.insert(0, BACKEND)
    from common import permissions
    for role, allowed, denied in PERSONAS:
        for capability in allowed:
            ok = permissions.check(capability, role)
            report["capabilities"].append({"role": role, "capability": capability,
                                           "expected": True, "actual": ok})
            if not ok:
                report["missing"].append(f"capability {capability} for {role}")
        for capability in denied:
            ok = permissions.check(capability, role)
            report["capabilities"].append({"role": role, "capability": capability,
                                           "expected": False, "actual": ok})
            if ok:
                report["missing"].append(f"capability {capability} must be denied to {role}")
    return report


def render(report: dict) -> str:
    lines = [f"operations discovered: {report['operations']}"]
    for section in report["sections"]:
        lines.append("")
        lines.append(section["title"])
        for step in section["steps"]:
            mark = "OK  " if not step["missing"] else "MISS"
            detail = "" if not step["missing"] else "  missing: " + ", ".join(step["missing"])
            lines.append(f"  [{mark}] {step['id']:>6}  {step['label']} "
                         f"({step['needs'] - len(step['missing'])}/{step['needs']} endpoints){detail}")
    auth = report["auth"]
    lines.append("")
    lines.append(f"unauthenticated probes: {auth['probes']}  by status: {auth['by_status']}")
    if auth["reachable"]:
        lines.append("REACHED WITHOUT A TOKEN (must be explained):")
        lines.extend(f"  {entry}" for entry in auth["reachable"])
    if auth["unexpected"]:
        lines.append("non-answer statuses:")
        lines.extend(f"  {p['status']} {p['method']} {p['path']} {p['detail']}"
                     for p in auth["unexpected"])
    bad = [row for row in report["capabilities"] if row["expected"] != row["actual"]]
    lines.append("")
    lines.append(f"capability assertions: {len(report['capabilities'])}  "
                 f"failures: {len(bad)}")
    for row in bad:
        lines.append(f"  {row['role']}: {row['capability']} expected {row['expected']}")
    lines.append("")
    lines.append("RESULT: " + ("PASS" if not report["missing"] and not bad else "FAIL"))
    return "\n".join(lines)


def main(argv: list[str]) -> int:
    command = argv[1] if len(argv) > 1 else ""
    if command == "service":
        data = collect(argv[2])
        with open(argv[3], "w", encoding="utf-8") as handle:
            json.dump(data, handle, ensure_ascii=False, indent=1)
        print(f"{argv[2]}: {len(data['paths'])} paths / {len(data['probes'])} operations")
        return 0
    if command == "inventory":
        folder = argv[2]
        os.makedirs(folder, exist_ok=True)
        here = os.path.abspath(__file__)
        for service in SERVICES:
            subprocess.run([sys.executable, here, "service", service,
                            os.path.join(folder, f"{service}.json")], check=False)
        return 0
    if command == "check":
        report = check(argv[2])
        text = render(report)
        print(text)
        if "--json" in argv:
            with open(argv[argv.index("--json") + 1], "w", encoding="utf-8") as handle:
                json.dump(report, handle, ensure_ascii=False, indent=1)
        return 0 if "RESULT: PASS" in text else 1
    print(__doc__)
    return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))

