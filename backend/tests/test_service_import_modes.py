"""The appointment image runs the service as *top-level modules*, not a package.

Why this module exists
----------------------
``backend/appointment/Dockerfile`` copies ``appointment/`` into ``/app`` and runs
``uvicorn main:app``, so inside the container every module is top-level: ``main``,
``cancellation``, ``tracking``. The test suite imports the same files as a
*package* (``from appointment.main import app``), which resolves
``from .attendance import ...`` but never ``from attendance import ...``; the
container is the other way round. That is why the service's sibling imports are
written as try-relative / except-absolute pairs — see the comment at
``appointment/main.py:40``.

F-5a deployment, 2026-11-30: ``cancellation.py`` carried only the relative form,
so every test passed and the built image died at startup with
``ImportError: attempted relative import with no known parent package``. No test
in this suite could see it, because they all import the package. This module
closes that gap by importing the service **the way the image does**, in a
subprocess so the two import modes never share an interpreter (a package import
would otherwise leave ``appointment`` resolvable and hide the failure).

What it does not prove — and says so
------------------------------------
* **Not that the image builds or is healthy.** It pins the import contract only;
  the build and the health check are verified on the host and reported.
* **Not that every service is covered.** Only ``appointment`` uses relative
  imports (measured: the other service packages contain none), so only
  ``appointment`` has two modes to disagree about.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

BACKEND = Path(__file__).resolve().parents[1]
SERVICE = BACKEND / "appointment"

#: Every module of the service, ``main`` first because it is what the image
#: starts. ``main`` imports the rest, but naming them locates a failure exactly.
MODULES = (
    "main",
    "appt_filters",
    "attendance",
    "cancellation",
    "dashboard",
    "overbooking",
    "report_export",
    "reports",
    "symptoms",
    "tracking",
)


def _run(code: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, "-c", code],
        capture_output=True,
        text=True,
        cwd=str(BACKEND),
    )


def test_the_service_imports_the_way_its_image_runs_it() -> None:
    """Flat modules, ``/app`` on the path: exactly the container's view."""

    code = (
        "import sys\n"
        f"sys.path[:0] = [{str(SERVICE)!r}, {str(BACKEND)!r}]\n"
        f"import {', '.join(MODULES)}\n"
        "print('FLAT_IMPORT_OK')\n"
    )
    completed = _run(code)
    assert completed.returncode == 0, completed.stderr[-2000:]
    assert "FLAT_IMPORT_OK" in completed.stdout


def test_the_service_still_imports_as_a_package() -> None:
    """The reverse mode: the one every test in this suite uses."""

    code = "from appointment.main import app\nprint('PACKAGE_IMPORT_OK', type(app).__name__)\n"
    completed = _run(code)
    assert completed.returncode == 0, completed.stderr[-2000:]
    assert "PACKAGE_IMPORT_OK" in completed.stdout
