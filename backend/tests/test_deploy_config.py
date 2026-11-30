"""F-5a / O-F5a-9 — the deployment contract for the public tracking base URL.

What this module is
-------------------
The URL encoded into a printed QR code has to be absolute, so the appointment
service reads ``AMSDP_PUBLIC_BASE_URL``; ``common/tracking_tokens.py`` keeps the
single authoritative reader, and the printed slip draws a *relative*
``/api/v1/track/<token>/qr`` so the surrounding page decides the origin. Two
things therefore have to stay true in the deployment, not just in the code:

* the variable is **injected into ``appointment`` and nothing else** — a second
  consumer would silently redefine the public origin for another service;
* an **unset** variable still yields the development default, so a checkout with
  no ``.env`` boots exactly as before.

The host-only Compose edit that first carried this (Ubuntu working tree, never
committed) is reconciled into ``docker-compose.yml`` by work package F-5a; this
module is what stops the next edit from quietly moving or dropping it.

What it does not prove — and says so
------------------------------------
* **It is not a substitute for ``docker compose config``.** The authoritative
  parse is Compose's own; this module pins the *contract* so a regression fails
  in the ordinary test run instead of at deployment time.
* **PyYAML is not a dependency of this repository**, so the file is read as text
  and the services blocks are located by indentation. If the Compose file is ever
  reformatted into a different indentation style, this module fails loudly rather
  than passing vacuously — ``test_parser_finds_every_service`` exists for exactly
  that reason.
* **It asserts nothing about a running deployment.** Whether the variable is
  actually set in ``.env`` is host state, verified on the host and recorded in the
  implementation report.
* **``docker-compose.demo.yml`` intentionally still lacks the variable** (open item
  O-F5a-5: the demo project falls back to ``localhost``). That gap is pinned by
  ``test_demo_project_still_lacks_the_public_base_url``; when it closes, delete
  that test rather than leaving it green and meaningless.
"""

from __future__ import annotations

import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
COMPOSE_PATH = REPO_ROOT / "docker-compose.yml"
DEMO_COMPOSE_PATH = REPO_ROOT / "docker-compose.demo.yml"

PUBLIC_BASE_URL_KEY = "AMSDP_PUBLIC_BASE_URL"
DEV_DEFAULT = "http://localhost:3100"

# A service key sits at exactly two spaces; anything deeper is a property of the
# service above it, anything at column zero (or a comment at column zero) ends the
# ``services:`` mapping.
_SERVICE_KEY = re.compile(r"^  ([a-z][a-z0-9_-]*):\s*$")


def _read(path: Path) -> str:
    # Text mode applies universal-newline translation, so this reads the CRLF
    # Windows working tree and the LF host checkout identically.
    return path.read_text(encoding="utf-8")


def _service_blocks(text: str) -> dict[str, str]:
    """Return ``{service_name: block_text}`` for the ``services:`` mapping.

    The block runs from the service key to the next two-space key. Indented
    comment lines belong to the block above them, which is what keeps the F-5a
    explanation attached to ``appointment``.
    """

    blocks: dict[str, str] = {}
    current: str | None = None
    buffer: list[str] = []
    in_services = False

    for line in text.splitlines():
        if not in_services:
            if line.rstrip() == "services:":
                in_services = True
            continue
        if line and not line.startswith(" "):
            break  # left the services mapping
        match = _SERVICE_KEY.match(line)
        if match:
            if current is not None:
                blocks[current] = "\n".join(buffer)
            current = match.group(1)
            buffer = []
            continue
        if current is not None:
            buffer.append(line)

    if current is not None:
        blocks[current] = "\n".join(buffer)
    return blocks


def _environment_block(block: str) -> str:
    """Return the ``environment:`` sub-block of a service block.

    Raises ``AssertionError`` when the service has no ``environment:`` key, which
    on this Compose file would mean the service lost its configuration entirely.
    """

    lines = block.splitlines()
    for index, line in enumerate(lines):
        if line.startswith("    environment:"):
            collected = [line]
            for follow in lines[index + 1:]:
                if follow.startswith("      ") or not follow.strip():
                    collected.append(follow)
                else:
                    break
            return "\n".join(collected)
    raise AssertionError("service block has no environment: key")


def test_parser_finds_every_service() -> None:
    """Guard against a vacuous pass if the file is reformatted."""

    blocks = _service_blocks(_read(COMPOSE_PATH))
    assert len(blocks) >= 10, sorted(blocks)
    for expected in ("appointment", "frontend", "queuing", "identity"):
        assert expected in blocks, sorted(blocks)


def test_appointment_environment_merges_the_shared_backend_env() -> None:
    """The F-5a edit must *add* to ``*backend-env``, never replace it."""

    appointment = _service_blocks(_read(COMPOSE_PATH))["appointment"]
    assert "    environment: *backend-env" not in appointment, (
        "appointment no longer overrides the environment: the shared backend "
        "anchor has been replaced instead of merged"
    )
    environment = _environment_block(appointment)
    assert "<<: *backend-env" in environment, environment


def test_appointment_injects_the_public_base_url_with_the_dev_default() -> None:
    appointment = _service_blocks(_read(COMPOSE_PATH))["appointment"]
    environment = _environment_block(appointment)
    expected = f"      {PUBLIC_BASE_URL_KEY}: ${{{PUBLIC_BASE_URL_KEY}:-{DEV_DEFAULT}}}"
    assert expected in environment, environment


def test_no_other_service_reads_the_public_base_url() -> None:
    """One consumer by design: a second one redefines the public origin."""

    text = _read(COMPOSE_PATH)
    blocks = _service_blocks(text)

    for name, block in blocks.items():
        if name == "appointment":
            continue
        assert PUBLIC_BASE_URL_KEY not in block, name

    # And nothing outside the services mapping either — the shared anchor
    # ``x-backend-env`` is where it would go if someone "simplified" this.
    outside = text.split("\nservices:\n", 1)[0]
    assert PUBLIC_BASE_URL_KEY not in outside

    # Count *definitions*, not references: the value line mentions the variable
    # twice (``AMSDP_PUBLIC_BASE_URL: ${AMSDP_PUBLIC_BASE_URL:-...}``), which is
    # the interpolation, not a second injection.
    definitions = [
        line for line in text.splitlines()
        if re.match(rf"^\s+{PUBLIC_BASE_URL_KEY}:", line)
    ]
    assert len(definitions) == 1, definitions


def test_demo_project_still_lacks_the_public_base_url() -> None:
    """Open item O-F5a-5, pinned deliberately.

    The demo Compose project was out of F-5a's authorised scope, so it keeps
    falling back to ``localhost``. If this assertion starts failing, O-F5a-5 has
    been closed: delete this test and record the closure.
    """

    assert DEMO_COMPOSE_PATH.exists(), DEMO_COMPOSE_PATH
    assert PUBLIC_BASE_URL_KEY not in _read(DEMO_COMPOSE_PATH)
