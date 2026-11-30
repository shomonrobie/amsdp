"""AMSDP live deployment — read-only verification probe.

Why this exists, and how it differs from ``_tools/amsdp_acceptance_probe.py``:

* the acceptance probe **imports this tree** and proves what *this tree* mounts;
* this probe **speaks HTTP** to a *running deployment* and proves what the
  deployment actually serves.

Both are read-only. Nothing here needs a credential, a login, a database
connection or a browser, and nothing here writes anything anywhere:

1. every service answers ``/health`` and names itself;
2. every ``GET`` path the *deployment* publishes in its own ``/openapi.json``
   refuses an unauthenticated request — no 2xx except where the route is
   deliberately public (see ``PUBLIC_BY_DESIGN``).  A route returning 2xx to an
   anonymous caller is a finding to explain, never a pass;
3. the frontend answers ``/``, and the pages this tree defines are inventoried
   as *served* or *absent* on the running build — an inventory, not a verdict:
   a page that exists only in the working tree is legitimately absent until the
   tree is committed and the image rebuilt;
4. with ``--ssh user@host`` the deployed schema revision is read from
   ``alembic_version`` with one ``psql`` SELECT.  That is the only command run
   on the host; it is a read, and no migration, seed, reset or write ever runs.

Usage
    python _tools/amsdp_live_readonly_check.py --host 192.168.68.108
    python _tools/amsdp_live_readonly_check.py --host 192.168.68.108 \\
        --ssh <account>@192.168.68.108 --json evidence.json

Exit 0 = every assertion held.  1 = at least one failed (the reason is printed).
2 = the probe could not run at all (bad arguments, no pages directory).
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PAGES_DIR = os.path.join(ROOT, "frontend", "pages")

# Host ports published by docker-compose.yml (container 8000-8007 / 3000).
SERVICES: list[tuple[str, int]] = [
    ("identity", 8110),
    ("organization", 8111),
    ("patient", 8112),
    ("doctor", 8113),
    ("scheduling", 8114),
    ("appointment", 8115),
    ("queuing", 8116),
    ("audit", 8117),
]
FRONTEND_PORT = 3100

# A syntactically valid stand-in for every path parameter.  No handler is
# reached: an anonymous caller is refused before it runs.
PLACEHOLDER = "00000000-0000-0000-0000-000000000000"

# A refusal.  422 is FastAPI validating a query string before authorisation;
# 405 is a documented path with no GET.  All five are "not served to an
# anonymous caller".
REFUSED = {401, 403, 404, 405, 422}

# Routes that answer an anonymous caller **on purpose**.  Each entry must say
# why; an unexplained 2xx stays a finding and fails the run.
PUBLIC_BY_DESIGN: dict[str, str] = {
    "/health": "liveness probe, no tenant data",
    "/openapi.json": "schema document, no tenant data",
    "/docs": "interactive API documentation, no tenant data",
    "/redoc": "interactive API documentation, no tenant data",
}


def http_get(url: str, timeout: float = 10.0) -> tuple[int, bytes]:
    """Return (status, body).  A transport failure is status 0, never an abort."""
    request = urllib.request.Request(url, method="GET",
                                     headers={"User-Agent": "amsdp-live-readonly-check"})
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return response.status, response.read()
    except urllib.error.HTTPError as exc:          # 4xx/5xx are evidence, not errors
        return exc.code, exc.read() or b""
    except Exception:                              # refused, timed out, DNS, TLS
        return 0, b""



def check_health(host: str, results: dict) -> list[str]:
    """1. Every service answers /health and names itself."""
    failures: list[str] = []
    rows = []
    for name, port in SERVICES:
        status, body = http_get(f"http://{host}:{port}/health")
        served = ""
        try:
            served = json.loads(body or b"{}").get("service", "")
        except Exception:
            served = ""
        ok = status == 200 and served == name
        rows.append({"service": name, "port": port, "status": status,
                     "reports": served, "ok": ok})
        if not ok:
            failures.append(
                f"{name}:{port}/health expected 200 + service={name!r}, "
                f"got {status} + {served!r}")
    results["health"] = rows
    return failures


def _concrete(path: str) -> str:
    """Fill every {param} so the route is reachable rather than failing on syntax."""
    return re.sub(r"\{[^}]*\}", PLACEHOLDER, path)


def check_anonymous_refusals(host: str, results: dict) -> list[str]:
    """2. No GET the deployment publishes serves an anonymous caller."""
    failures: list[str] = []
    public: list[dict] = []
    rows: list[dict] = []
    for name, port in SERVICES:
        status, body = http_get(f"http://{host}:{port}/openapi.json", timeout=20)
        if status != 200:
            failures.append(f"{name}:{port}/openapi.json returned {status} — "
                            f"cannot enumerate what the deployment serves")
            rows.append({"service": name, "port": port, "paths": 0,
                         "openapi_status": status})
            continue
        try:
            schema = json.loads(body)
        except Exception as exc:
            failures.append(f"{name}:{port}/openapi.json is not JSON ({exc})")
            continue

        paths = sorted(schema.get("paths", {}))
        for path in paths:
            if "get" not in schema["paths"][path]:
                continue                       # never fire POST/PATCH/DELETE here
            url = f"http://{host}:{port}{_concrete(path)}"
            code, _ = http_get(url, timeout=15)
            row = {"service": name, "port": port, "path": path, "status": code}
            rows.append(row)
            if code in REFUSED:
                continue
            if code == 0:
                failures.append(f"{name} GET {path} → no response")
            elif 200 <= code < 300:
                if path in PUBLIC_BY_DESIGN:
                    row["public_by_design"] = PUBLIC_BY_DESIGN[path]
                    public.append(row)
                else:
                    failures.append(
                        f"{name} GET {path} answered {code} to an anonymous caller "
                        f"— either the route is public and PUBLIC_BY_DESIGN must "
                        f"say why, or the authorisation boundary leaked")
            else:
                failures.append(f"{name} GET {path} → unexpected {code}")
        rows.append({"service": name, "port": port, "paths": len(paths),
                     "openapi_status": status})
    results["anonymous"] = {"rows": rows, "public_by_design": public}
    return failures


def page_routes() -> list[tuple[str, str]]:
    """Every page this tree defines, as (route, source file)."""
    found: list[tuple[str, str]] = []
    if not os.path.isdir(PAGES_DIR):
        return found
    for directory, _dirs, files in os.walk(PAGES_DIR):
        for filename in files:
            if not filename.endswith(".js") or filename.startswith("_"):
                continue
            full = os.path.join(directory, filename)
            relative = os.path.relpath(full, PAGES_DIR).replace(os.sep, "/")
            route = "/" + relative[:-3]
            if route.endswith("/index"):
                route = route[: -len("index")]
            route = re.sub(r"\[[^\]]+\]", "x", route)
            found.append((route, relative))
    return sorted(found)


def check_frontend(host: str, results: dict) -> list[str]:
    """3. The build serves something, and each page is served or absent."""
    failures: list[str] = []
    status, body = http_get(f"http://{host}:{FRONTEND_PORT}/", timeout=20)
    build = ""
    match = re.search(rb'"buildId":"([^"]+)"', body or b"")
    if match:
        build = match.group(1).decode("ascii", "replace")
    if status != 200:
        failures.append(f"frontend:{FRONTEND_PORT}/ returned {status} — "
                        f"is the frontend container up?")
    results["frontend"] = {"port": FRONTEND_PORT, "root_status": status,
                           "build_id": build, "pages": []}

    routes = page_routes()
    if not routes:
        return failures
    for route, source in routes:
        code, _ = http_get(f"http://{host}:{FRONTEND_PORT}{route}", timeout=15)
        results["frontend"]["pages"].append(
            {"route": route, "source": source, "status": code,
             "served": code == 200})
    return failures


def tree_head() -> tuple[str, str]:
    """The alembic revision this tree expects, read without a database.

    Uses alembic's own script directory — no engine is created and no
    connection is opened — so the answer is the same one a migration run would
    act on.  Returns (head, note); head is "" when the graph cannot be read.
    """
    try:
        from alembic.config import Config
        from alembic.script import ScriptDirectory

        config = Config(os.path.join(ROOT, "backend", "alembic.ini"))
        config.set_main_option("script_location",
                               os.path.join(ROOT, "backend", "alembic"))
        heads = ScriptDirectory.from_config(config).get_heads()
    except Exception as exc:                       # alembic absent, bad config
        return "", f"revision graph unreadable: {type(exc).__name__}: {exc}"
    if len(heads) != 1:
        return "", f"{len(heads)} heads in the tree: {', '.join(sorted(heads))}"
    return heads[0], ""


def read_schema_head(ssh_target: str, remote_dir: str, results: dict) -> list[str]:
    """4. Read alembic_version on the host.  One SELECT and nothing else."""
    failures: list[str] = []
    remote = (f"cd {remote_dir} && docker compose exec -T db psql "
              f"-U amsdp -d amsdp -c 'select version_num from alembic_version;'")
    command = ["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=10",
               ssh_target, remote]
    try:
        done = subprocess.run(command, capture_output=True, text=True, timeout=90)
    except Exception as exc:
        failures.append(f"ssh {ssh_target} failed: {type(exc).__name__}: {exc}")
        return failures
    output = (done.stdout or "") + (done.stderr or "")
    head = ""
    for line in output.splitlines():
        candidate = line.strip()
        if re.fullmatch(r"[0-9a-zA-Z_]{6,64}", candidate) and "version_num" not in candidate:
            head = candidate
            break
    results["schema"] = {"ssh": ssh_target, "remote_dir": remote_dir,
                         "exit": done.returncode, "head": head}
    if done.returncode != 0 or not head:
        failures.append(f"alembic_version not read (ssh exit {done.returncode})")
    return failures


def _print_health(rows: list[dict]) -> None:
    print("  1. service health")
    for row in rows:
        mark = "ok  " if row["ok"] else "FAIL"
        print(f"     {mark} {row['service']:<13} :{row['port']} "
              f"HTTP {row['status']} reports={row['reports'] or '-'}")


def _print_anonymous(block: dict) -> None:
    print("  2. anonymous refusals (every GET the deployment publishes)")
    totals: dict[str, list[int]] = {}
    for row in block["rows"]:
        if "path" not in row:
            print(f"     {row['service']:<13} :{row['port']} "
                  f"{row['paths']} paths (openapi HTTP {row['openapi_status']})")
            continue
        bucket = totals.setdefault(row["service"], [0, 0])
        bucket[0] += 1
        if row["status"] in REFUSED:
            bucket[1] += 1
        else:
            print(f"     ANOMALY {row['service']} GET {row['path']} "
                  f"-> {row['status']}")
    for service, (total, refused) in totals.items():
        print(f"     {service:<13} {refused}/{total} refused anonymously")
    for row in block["public_by_design"]:
        print(f"     public by design: {row['service']} {row['path']} "
              f"({row['public_by_design']})")


def _print_frontend(block: dict) -> None:
    print(f"  3. frontend on :{block['port']} - root HTTP {block['root_status']}, "
          f"buildId={block['build_id'] or '-'}")
    for row in block["pages"]:
        mark = "served" if row["served"] else "absent"
        print(f"     {mark:<7} {row['route']:<28} ({row['source']}) "
              f"HTTP {row['status']}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Read-only verification of a running AMSDP deployment.")
    parser.add_argument("--host", required=True,
                        help="host serving the published ports (e.g. 192.168.68.108)")
    parser.add_argument("--ssh", default="",
                        help="user@host for the read-only alembic_version read; "
                             "omit to skip the schema check")
    parser.add_argument("--remote-dir", default="/home/shomonrobie/amsdp",
                        help="repository directory on the host")
    parser.add_argument("--json", default="",
                        help="write the full evidence record to this file")
    args = parser.parse_args(argv)

    if not os.path.isdir(PAGES_DIR):
        print(f"no frontend pages directory at {PAGES_DIR}", file=sys.stderr)
        return 2

    print(f"AMSDP live read-only check - host {args.host}")
    print("  GET only.  No credential, no login, no write, no browser.")
    results: dict = {"host": args.host}
    failures: list[str] = []

    failures += check_health(args.host, results)
    _print_health(results["health"])

    failures += check_anonymous_refusals(args.host, results)
    _print_anonymous(results["anonymous"])

    failures += check_frontend(args.host, results)
    _print_frontend(results["frontend"])

    expected, note = tree_head()
    results["tree_head"] = {"head": expected, "note": note}
    if args.ssh:
        failures += read_schema_head(args.ssh, args.remote_dir, results)
        head = results.get("schema", {}).get("head", "")
        print(f"  4. deployed schema head: {head or 'not read'} "
              f"(read-only SELECT from alembic_version)")
        print(f"     this tree expects:  {expected or 'unknown'}"
              f"{' - ' + note if note else ''}")
        if not expected:
            failures.append(f"tree revision head not established ({note})")
        elif not head:
            pass                                    # already recorded by the reader
        elif head != expected:
            failures.append(
                f"deployed schema is at {head}, the tree expects {expected} - "
                f"the running stack predates the migrations this tree carries")
    else:
        print(f"  4. deployed schema head: skipped (no --ssh); "
              f"this tree expects {expected or 'unknown'}")

    results["failures"] = failures
    if args.json:
        with open(args.json, "w", encoding="utf-8") as handle:
            json.dump(results, handle, indent=2, sort_keys=True)
        print(f"\n  evidence written to {args.json}")

    print()
    if failures:
        print(f"FAILED - {len(failures)} finding(s):")
        for line in failures:
            print(f"  - {line}")
        return 1
    print("PASSED - every assertion held.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
