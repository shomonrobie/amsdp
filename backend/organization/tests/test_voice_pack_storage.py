"""Where an organisation voice pack's audio actually lives — O-P3A6-13.

Why this file exists (2026-12-08)
---------------------------------
O-P3A6-12 found that ``voice_packs.PACK_ROOT`` resolves to ``/var/voice-packs``
**inside the image** (``organization/Dockerfile`` copies ``organization/`` into
``/app`` and ``WORKDIR`` is ``/app``, so the default
``dirname(dirname(__file__)) + var/voice-packs`` escapes ``/app`` to ``/``), and
that the ``organization`` service in ``docker-compose.yml`` mounts **no volume**
— ``docker inspect`` reports ``Mounts: []``.  Every uploaded asset therefore lives
in the container's writable layer: a recreate destroys the audio while the
``voice_packs`` row survives and still references it.

This module pins the *application* half of that finding so the fix can be judged
on behaviour rather than on a Compose line:

* assets are written under ``PACK_ROOT``, one directory per pack id;
* a pack id or asset path that could escape that directory is refused **before**
  a byte is written;
* the stored metadata is a *relative* path, so moving the root (a mount, an
  override, another host) does not invalidate a single row;
* a missing required asset is detectable from stored metadata alone;
* rewriting an asset replaces its bytes rather than accumulating files;
* the audio gate is tenant-scoped.

Deliberately dependency-free, like ``test_voice_pack_policy.py``: no database, no
HTTP client, no Docker.  ``PACK_ROOT`` is monkeypatched to ``tmp_path``, exactly
as ``test_voice_packs_api.py`` does, so nothing here can touch a real root.  The
route-level half — ``GET /{pack_id}/assets/{asset_path}`` — needs a ``voice_packs``
row and stays in ``test_voice_packs_api.py``, which requires an approved test
database (``.clinerules`` §13.5) and is reported as unexecuted until one exists.
"""

import base64
import hashlib
import os
import subprocess
import sys
from types import SimpleNamespace

import pytest
from fastapi import HTTPException

from organization import voice_pack_policy as policy
from organization import voice_packs as pack_module

#: Deterministic bytes carrying a real RIFF/WAVE signature: the storage layer
#: never decodes the container (validation does, upstream), so any reproducible
#: payload proves the round trip.
AUDIO = b"RIFF$\x00\x00\x00WAVEfmt " + b"\x00" * 24

ORG_A = "org-a"
ORG_B = "org-b"


def asset(path, data=AUDIO):
    """One ``files`` entry in the shape the upload endpoint hands to the writer."""
    return {"path": path,
            "contentBase64": base64.b64encode(data).decode("ascii")}


def auth(role="org_admin", organization_id=ORG_A):
    """The two ``AuthContext`` attributes the visibility gate reads.

    ``AuthContext`` is built by the token dependency; the gate only touches
    ``role`` and ``organization_id``, so a namespace is the honest minimum for a
    unit test and needs no token machinery.
    """
    return SimpleNamespace(role=role, organization_id=organization_id)


def pack_row(pack_id, *, owner=ORG_A, status=policy.SELECTABLE_STATUS,
             available=True, manifest=None):
    """The attributes of a ``VoicePack`` row that the storage and gate paths use."""
    return SimpleNamespace(id=pack_id, organization_id=owner, status=status,
                           available_to_organizations=available,
                           manifest=manifest if manifest is not None
                           else {"version": "1.0", "assets": []})


def sha256_file(path):
    with open(path, "rb") as handle:
        return hashlib.sha256(handle.read()).hexdigest()


@pytest.fixture(autouse=True)
def storage_root(tmp_path, monkeypatch):
    """Point the module at a throwaway root and hand the path to the test."""
    root = tmp_path / "voice-packs"
    root.mkdir()
    monkeypatch.setattr(pack_module, "PACK_ROOT", str(root))
    return root


# ---------------------------------------------------------------------------
# 1-2. Writing and reading through the storage interface
# ---------------------------------------------------------------------------

def test_an_uploaded_asset_is_written_under_the_storage_root_and_reads_back_unchanged(storage_root):
    written = pack_module._write_assets("platform.en.test.v1",
                                       [asset("en/phrase/welcome.mp3")])

    target = storage_root / "platform.en.test.v1" / "en" / "phrase" / "welcome.mp3"
    assert written == 1
    assert target.is_file()
    assert target.read_bytes() == AUDIO
    assert sha256_file(target) == hashlib.sha256(AUDIO).hexdigest()


def test_a_nested_asset_path_creates_its_directories_inside_the_pack_directory(storage_root):
    pack_module._write_assets("pack.org.v1",
                              [asset("en/a.mp3"), asset("bn/a.mp3")])

    pack_dir = storage_root / "pack.org.v1"
    assert (pack_dir / "en" / "a.mp3").is_file()
    assert (pack_dir / "bn" / "a.mp3").is_file()
    # Exactly one directory per pack id: the storage key carries no host detail.
    assert sorted(p.name for p in storage_root.iterdir()) == ["pack.org.v1"]


# ---------------------------------------------------------------------------
# 3-4. Storage-root enforcement and traversal refusal
# ---------------------------------------------------------------------------

def test_the_pack_directory_always_sits_inside_the_storage_root(storage_root):
    directory = pack_module._pack_dir("pack.org.v1")

    root = os.path.realpath(str(storage_root))
    assert os.path.realpath(directory).startswith(root + os.sep)


def test_the_storage_root_is_an_absolute_path():
    """Configuration validation: a relative root would follow the process CWD."""
    assert os.path.isabs(pack_module.PACK_ROOT)


def test_a_pack_id_that_could_escape_the_root_is_refused(storage_root):
    for bad in ("../escape", "..", ".", "a/b", "a\\b", "/var/voice-packs",
                "x" * 81, "", "-leading-dash"):
        with pytest.raises(HTTPException) as refused:
            pack_module._pack_dir(bad)
        assert refused.value.status_code == 422
    # Nothing was created for a refused id.
    assert list(storage_root.iterdir()) == []


def test_an_asset_path_that_could_escape_the_pack_directory_is_refused_and_writes_nothing(storage_root):
    """The second of two independent checks, exercised directly.

    The route refuses these earlier — ``policy.validate_pack_upload`` re-validates
    every ``files[].path`` and turns a refusal into a ``422`` problem list — so this
    call is unreachable through the API.  That is the point of testing it: if the
    first check is ever loosened, the writer still refuses.
    """
    for bad in ("../evil.mp3", "/etc/passwd.mp3", "en/../../evil.mp3",
                "en\\evil.mp3", "C:/evil.mp3", "en//evil.mp3"):
        with pytest.raises((policy.PolicyError, HTTPException)) as refused:
            pack_module._write_assets("pack.org.v1", [asset(bad)])
        assert getattr(refused.value, "status", 422) == 422

    # The refusals happened before any file was written, inside or outside the root.
    assert not (storage_root / "evil.mp3").exists()
    assert not (storage_root.parent / "evil.mp3").exists()
    assert not (storage_root / "pack.org.v1").exists()



# ---------------------------------------------------------------------------
# 5. Missing assets, and database/file consistency without a database
# ---------------------------------------------------------------------------

def test_a_missing_required_asset_is_reported_from_stored_metadata(storage_root):
    """This is the check that stops a half-populated pack being published.

    It reads ``pack.manifest`` and the filesystem only, so it proves the
    *metadata is sufficient* to detect a row whose audio did not survive — the
    exact failure mode of O-P3A6-13 — without needing a database.
    """
    row = pack_row("pack.org.v1", manifest={"version": "1.0", "assets": [
        {"id": "welcome", "required": True, "playbackFile": "en/welcome.mp3"},
        {"id": "extra", "required": False, "playbackFile": "en/extra.mp3"},
    ]})

    assert pack_module._file_problems(row) == ["asset welcome:missing_file"]

    pack_module._write_assets("pack.org.v1", [asset("en/welcome.mp3")])
    assert pack_module._file_problems(row) == []          # only *required* assets


# ---------------------------------------------------------------------------
# 6-7. Failed and repeated writes
# ---------------------------------------------------------------------------

def test_a_payload_that_is_not_base64_writes_nothing(storage_root):
    written = pack_module._write_assets(
        "pack.org.v1", [{"path": "en/a.mp3", "contentBase64": "not base64!"}])

    assert written == 0
    assert not (storage_root / "pack.org.v1" / "en" / "a.mp3").exists()


def test_rewriting_an_asset_replaces_its_bytes_and_creates_no_second_file(storage_root):
    """Replacement is a last-write-wins overwrite inside the pack's own directory."""
    pack_module._write_assets("pack.org.v1", [asset("en/a.mp3", b"first")])
    pack_module._write_assets("pack.org.v1", [asset("en/a.mp3", b"second")])

    files = [p for p in (storage_root / "pack.org.v1").rglob("*") if p.is_file()]
    assert len(files) == 1
    assert files[0].read_bytes() == b"second"


@pytest.mark.skipif(os.name == "nt",
                    reason="POSIX directory modes are not enforceable on NTFS")
def test_a_read_only_pack_directory_refuses_the_write(storage_root):
    """A permission failure surfaces as an exception — never as a silent success.

    Advisory when running as root; this asserts what an unprivileged service user
    meets, which is what an approved mount with restrictive ownership produces.
    """
    directory = storage_root / "pack.org.v1"
    (directory / "en").mkdir(parents=True)
    directory.chmod(0o500)
    try:
        with pytest.raises((PermissionError, OSError)):
            pack_module._write_assets("pack.org.v1", [asset("en/new.mp3")])
        assert not (directory / "en" / "new.mp3").exists()
    finally:
        directory.chmod(0o700)


# ---------------------------------------------------------------------------
# 8. Tenant-scoped asset retrieval
# ---------------------------------------------------------------------------

def test_another_organisation_cannot_stream_a_tenant_packs_audio():
    pack = pack_row("pack.org.v1", owner=ORG_B)

    assert pack_module._may_stream(pack, auth(organization_id=ORG_A)) is False
    assert pack_module._may_stream(pack, auth(organization_id=ORG_B)) is True
    assert pack_module._may_stream(pack, auth("super_admin", None)) is True


def test_an_unpublished_pack_streams_only_to_a_caller_who_may_administer_it():
    draft = pack_row("pack.org.v1", status=policy.PACK_STATUS["DRAFT"])

    assert pack_module._may_stream(draft, auth("receptionist")) is False
    assert pack_module._may_stream(draft, auth("org_admin")) is True


def test_a_platform_pack_reaches_a_tenant_only_when_it_has_been_released():
    released = pack_row("platform.en.draft.v1", owner=None)
    assert pack_module._may_stream(released, auth("receptionist")) is True

    withheld = pack_row("platform.en.draft.v1", owner=None, available=False)
    assert pack_module._may_stream(withheld, auth("receptionist")) is False


# ---------------------------------------------------------------------------
# 9. Storage configuration
# ---------------------------------------------------------------------------

def test_the_storage_root_honours_the_configured_override(tmp_path):
    """``AMSDP_VOICE_PACK_ROOT`` must win, in the layout the image actually uses.

    Run in a subprocess so the module is imported fresh with the variable set —
    ``PACK_ROOT`` is computed once at import, which is why a deployment cannot
    change it by restarting an existing container.  The flat ``import voice_packs``
    matches ``uvicorn main:app`` inside the image (see
    ``test_container_layout_import.py``).
    """
    backend_dir = os.path.dirname(os.path.dirname(os.path.dirname(
        os.path.abspath(__file__))))
    org_dir = os.path.join(backend_dir, "organization")
    override = str(tmp_path / "override-root")

    code = (
        "import sys\n"
        f"sys.path.insert(0, {org_dir!r})\n"
        f"sys.path.insert(0, {backend_dir!r})\n"
        "import voice_packs\n"
        "print(voice_packs.PACK_ROOT)\n"
    )
    completed = subprocess.run(
        [sys.executable, "-c", code], cwd=org_dir, capture_output=True,
        text=True, timeout=180,
        env={**os.environ, "AMSDP_VOICE_PACK_ROOT": override, "PYTHONPATH": ""},
    )

    assert completed.returncode == 0, completed.stderr
    assert completed.stdout.strip() == override


