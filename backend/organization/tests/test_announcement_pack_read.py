"""O-P3A6-1 — the queue terminal's narrow announcement-pack read.

``GET /api/v1/orgs/{org_id}/announcement-pack`` exists because the configuration
*screen* route is gated on ``org.read``, which no queue-operating role holds:
``branch_admin``, ``receptionist``, ``doctor`` and ``assistant`` all hold
``queue.view`` and no ``org.read``, so a terminal could not learn which published
pack was in force, silently fell back to the built-in draft, and a published pack
was never heard at the facilities the playback feature was written for.

**Why this module needs no database.**  The change's contribution to safety is
three decisions — the capability gate, the tenant gate, and the response
projection — and all three are taken before or independently of persistence.  So
the tests use the *real* router, the *real* ``require_permission`` dependency and
the *real* ``_scoped_org`` gate, with only two things stood in for:

* ``get_current_user``, overridden through ``app.dependency_overrides`` (the
  supported FastAPI seam), because it loads the staff row from PostgreSQL; and
* ``SessionFactory``, replaced by a stand-in that answers the three reads the
  route makes with the rows a database would return — *given* rows, never a
  re-implementation of the query.

That keeps the module runnable anywhere, writes nothing, connects to nothing, and
needs no ``AMSDP_TEST_MODE`` (``backend/conftest.py``).  What it therefore does
*not* prove is the visibility predicate itself — that an unreleased platform pack
or a foreign tenant's pack is excluded by SQL.  That is
``test_voice_packs_api.py`` (PostgreSQL-backed).  The narrow route reuses the same
``_visible_pack_rows`` query as the screen route, which is why it inherits that
predicate unchanged; §5 below asserts the reuse structurally.

**R-2 (decision O-1)** added the response's fifth field, ``language_attestation``:
a signed assertion of the ``language`` the same answer publishes, which the queue
service verifies when a terminal claims an announcement.  §3b proves it is minted
from the value that was resolved, for the organisation that answered, and that the
policy projection and the screen route are untouched by it.

Run: ``cd backend && pytest organization/tests/test_announcement_pack_read.py``
"""

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from common.announcement_attestation import verify as verify_language_attestation
from common.auth import AuthContext, get_current_user
from common.models import Organization
from common.permissions import check as permission_check
from organization import announcement_config as config_module
from organization import voice_packs as pack_module
from organization.voice_packs import VoicePack

ORG = "p3a6-org-0001"
OTHER_ORG = "p3a6-org-0002"
PACK = "p3a6-en-female-1"

#: The approved narrow route, and the screen route it deliberately does not touch.
NARROW = "/api/v1/orgs/{org_id}/announcement-pack"
SCREEN = "/api/v1/orgs/{org_id}/announcement-config"

#: Every role that operates a queue, and the two that may configure one.
QUEUE_ROLES = ("branch_admin", "receptionist", "doctor", "assistant")
ADMIN_ROLES = ("super_admin", "org_admin")


# ---------------------------------------------------------------------------
# A stand-in for the three reads the route makes
# ---------------------------------------------------------------------------

class _Rows:
    """The slice of SQLAlchemy's ``Query`` the routes actually use."""

    def __init__(self, rows):
        self._rows = list(rows)

    def filter(self, *_args, **_kwargs):
        # The rows handed in *are* the query's answer.  Modelling the predicate
        # here would mean asserting it against itself; the SQL half is the
        # PostgreSQL module's job.
        return self

    def first(self):
        return self._rows[0] if self._rows else None

    def all(self):
        return list(self._rows)


class _Session:
    """Answers the organisation, pack and platform-configuration reads."""

    def __init__(self, *, org, packs=(), platform=None):
        self._org = org
        self._packs = list(packs)
        self._platform = platform
        self.queried = []

    def query(self, model):
        self.queried.append(getattr(model, "__name__", repr(model)))
        if model is Organization:
            return _Rows([self._org] if self._org is not None else [])
        if model is VoicePack:
            return _Rows(self._packs)
        if model is config_module.AnnouncementPlatformConfig:
            return _Rows([self._platform] if self._platform is not None else [])
        raise AssertionError(f"unexpected query for {model!r}")

    def close(self):
        self.closed = True


def _org_row(org_id=ORG, *, language="en", voice_packs=None):
    """An organisation whose announcement override names *voice_packs*."""
    config = {}
    if language is not None or voice_packs:
        config["announcement"] = {"language": language,
                                  "voice_packs": dict(voice_packs or {})}
    return Organization(id=org_id, name=org_id, code=org_id.upper(),
                        timezone="Asia/Dhaka", locale="en",
                        facility_type="clinic", config=config)


def _pack(pack_id=PACK, *, owner=ORG, language="en", status="published",
          available=False):
    """A voice-pack row in the shape ``voice_packs._row`` reads."""
    return VoicePack(id=pack_id, organization_id=owner, language=language,
                     voice_name="female-1", description="test voice",
                     personality="calm", version=1, status=status,
                     base_path="", manifest={"version": "1.0", "assets": []},
                     compatibility={"manifestSchema": "1.0"},
                     available_to_organizations=available,
                     validation_status="pass", review_status="approved")


class _World:
    """The rows a request would see, and a client factory that reads them."""

    def __init__(self):
        # The organisation has configured the (published) pack for English; the
        # Bangla side is left unset on purpose, so the tests also prove the two
        # languages resolve independently.
        self.org = _org_row(voice_packs={"en": PACK})
        self.packs = []
        self.platform = None
        self.sessions = []

    def install(self, monkeypatch):
        def session_factory():
            session = _Session(org=self.org, packs=self.packs,
                               platform=self.platform)
            self.sessions.append(session)
            return session

        monkeypatch.setattr(config_module, "SessionFactory", session_factory)

    def client(self, role, organization_id=ORG):
        """A client authenticated as *role* in *organization_id*."""
        app = FastAPI()
        app.include_router(config_module.router)
        app.dependency_overrides[get_current_user] = lambda: AuthContext(
            user_id="user-" + role, organization_id=organization_id,
            branch_id="p3a6-br", role=role, username=role, locale="en",
            status="active", token_payload={})
        return TestClient(app)


@pytest.fixture()
def world(monkeypatch):
    """A tenant whose override names a published pack, and no database."""
    landed = _World()
    landed.install(monkeypatch)
    return landed


def narrow(world, role, organization_id=ORG):
    """``GET`` the narrow read as *role*, scoped to *organization_id*."""
    return world.client(role, organization_id).get(
        NARROW.format(org_id=organization_id))


def screen(world, role, organization_id=ORG):
    """``GET`` the configuration screen read as *role*."""
    return world.client(role, organization_id).get(
        SCREEN.format(org_id=organization_id))


# ---------------------------------------------------------------------------
# 1. The roles that operate a queue can read the selection in force
# ---------------------------------------------------------------------------

def test_a_branch_administrator_reads_the_selection_in_force(world):
    world.packs = [_pack()]
    response = narrow(world, "branch_admin")
    assert response.status_code == 200, response.text
    body = response.json()
    assert body["language"] == "en"
    assert body["voice_packs"]["en"] == PACK
    assert body["sources"]["en"] == "organization"
    # English and Bangla resolve independently: the unset language is *absent*,
    # never substituted with the other one's pack (assignment §3.4).
    assert body["voice_packs"]["bn"] is None
    assert body["sources"]["bn"] == "none"
    assert {"language": "bn", "source": "builtin",
            "reason": "no_voice_pack"} in body["warnings"]


def test_a_receptionist_reads_exactly_the_same_answer(world):
    world.packs = [_pack()]
    branch_admin = narrow(world, "branch_admin")
    receptionist = narrow(world, "receptionist")
    assert receptionist.status_code == 200, receptionist.text
    assert receptionist.json() == branch_admin.json()
    assert receptionist.json()["voice_packs"]["en"] == PACK


def test_a_doctor_and_an_assistant_read_it_too(world):
    world.packs = [_pack()]
    answers = {}
    for role in ("doctor", "assistant"):
        response = narrow(world, role)
        assert response.status_code == 200, (role, response.text)
        answers[role] = response.json()
    assert answers["doctor"] == answers["assistant"]
    assert answers["doctor"]["voice_packs"]["en"] == PACK


def test_a_platform_default_is_named_as_the_platform(world):
    """A released platform pack still resolves, and says where it came from."""
    world.org = _org_row(language=None)
    world.platform = config_module.AnnouncementPlatformConfig(
        id="platform", language="en", voice_packs={"en": PACK})
    world.packs = [_pack(owner=None, available=True)]
    body = narrow(world, "receptionist").json()
    assert body["voice_packs"]["en"] == PACK
    assert body["sources"]["en"] == "platform"


def test_the_matrix_still_denies_these_roles_org_read(world):
    """The premise of the whole change, asserted rather than remembered.

    If a future owner decision grants ``org.read`` to the queue roles, this test
    fails and the narrow route can be re-examined on evidence — which is better
    than the premise quietly changing underneath the design.
    """
    for role in QUEUE_ROLES:
        assert permission_check("queue.view", role), role
        assert not permission_check("org.read", role), role
    for role in ADMIN_ROLES:
        assert permission_check("queue.view", role), role
        assert permission_check("org.read", role), role


# ---------------------------------------------------------------------------
# 2. The gate is the capability, and the tenant is the token
# ---------------------------------------------------------------------------

def test_a_principal_without_queue_view_is_refused(world):
    world.packs = [_pack()]
    response = narrow(world, "no_queue_view")
    assert response.status_code == 403, response.text
    # The refusal is the dependency's, so nothing was read and no session was
    # opened: the capability gate is in front of persistence, not behind it.
    assert world.sessions == []


def test_a_foreign_organisation_is_the_established_non_disclosing_404(world):
    """A tenant asking for another tenant's selection learns nothing.

    404 and the same sentence the screen route answers — never a 403, which would
    confirm that the organisation exists (``.clinerules`` §3).
    """
    world.packs = [_pack()]
    for role in ("branch_admin", "receptionist"):
        response = world.client(role, ORG).get(NARROW.format(org_id=OTHER_ORG))
        assert response.status_code == 404, (role, response.text)
        assert response.json()["detail"] == "organization not found"
    # The gate runs before the session is opened, so the foreign organisation was
    # never even looked up.
    assert world.sessions == []


def test_the_platform_administrator_keeps_its_cross_organisation_read(world):
    """``_scoped_org``'s platform branch is preserved, not bypassed."""
    world.org = _org_row(OTHER_ORG, voice_packs={"en": PACK})
    world.packs = [_pack(owner=OTHER_ORG)]
    response = world.client("super_admin", ORG).get(
        NARROW.format(org_id=OTHER_ORG))
    assert response.status_code == 200, response.text
    assert response.json()["voice_packs"]["en"] == PACK


# ---------------------------------------------------------------------------
# 3. The response is narrow, on the server
# ---------------------------------------------------------------------------

APPROVED_FIELDS = {"language", "voice_packs", "sources", "warnings",
                   "language_attestation"}


def test_the_response_carries_only_the_approved_fields(world):
    world.packs = [_pack()]
    body = narrow(world, "receptionist").json()
    assert set(body) == APPROVED_FIELDS
    for forbidden in ("available_packs", "updated_by", "updated_at",
                      "organization", "organization_id", "platform",
                      "resolved"):
        assert forbidden not in body, forbidden


def test_the_field_list_is_the_one_the_route_projects(world):
    assert tuple(config_module.PACK_SELECTION_FIELDS) == (
        "language", "voice_packs", "sources", "warnings")
    assert config_module.PACK_SELECTION_CAPABILITY == "queue.view"


# ---------------------------------------------------------------------------
# 3b. The assertion of the language (R-2, decision O-1)
# ---------------------------------------------------------------------------

def test_the_answer_carries_a_verifiable_assertion_of_its_own_language(world):
    """The terminal's answer proves the language it publishes, and only that one."""
    world.packs = [_pack()]
    body = narrow(world, "receptionist").json()
    assert body["language_attestation"], "the assertion is part of the contract"
    assert verify_language_attestation(body["language_attestation"], ORG) == (
        body["language"], "")


def test_the_assertion_follows_the_facility_rather_than_the_default(world):
    """A Bangla-configured facility asserts Bangla, whatever its pack situation is."""
    world.org = _org_row(language="bn", voice_packs={"bn": PACK})
    world.packs = [_pack(language="bn")]
    body = narrow(world, "branch_admin").json()
    assert body["language"] == "bn"
    assert verify_language_attestation(body["language_attestation"], ORG) == ("bn", "")


def test_the_assertion_is_minted_for_the_organisation_that_answered(world):
    """A platform operator reading another tenant's selection gets *that* tenant."""
    world.org = _org_row(OTHER_ORG, voice_packs={"en": PACK})
    world.packs = [_pack(owner=OTHER_ORG)]
    body = world.client("super_admin", ORG).get(
        NARROW.format(org_id=OTHER_ORG)).json()
    assert verify_language_attestation(body["language_attestation"], OTHER_ORG) == (
        "en", "")
    # It is not an assertion for the caller's own organisation.
    assert verify_language_attestation(body["language_attestation"], ORG) == (
        "", "org_mismatch")


def test_the_assertion_is_added_by_the_route_not_by_the_policy_projection(world):
    """`resolve_config`'s projection stays four fields, so the screen cannot drift."""
    organization_config = config_module.get_announcement_config(
        {"announcement": {"language": "en", "voice_packs": {}}})
    projected = config_module.resolved_pack_selection(
        {}, organization_config, [], ORG)
    assert set(projected) == set(config_module.PACK_SELECTION_FIELDS)
    assert config_module.PACK_SELECTION_ATTESTATION not in projected

    whole = config_module.published_pack_selection(
        {}, organization_config, [], ORG)
    assert set(whole) == APPROVED_FIELDS
    # The assertion describes whatever was emitted — never a second resolution.
    assert verify_language_attestation(
        whole["language_attestation"], ORG) == (whole["language"], "")


def test_the_screen_route_does_not_carry_the_assertion(world):
    """The assertion exists for the delivery claim; the configuration screen has no
    delivery to make, so widening it would be an unapproved surface change."""
    world.packs = [_pack()]
    body = screen(world, "org_admin").json()
    assert config_module.PACK_SELECTION_ATTESTATION not in body


def test_the_screen_route_still_answers_the_wider_view(world):
    """The narrowing is real: the screen keeps the fields the terminal may not see."""
    world.packs = [_pack()]
    body = screen(world, "org_admin").json()
    assert "available_packs" in body
    assert "organization_id" in body
    assert "organization" in body
    assert "platform" in body


# ---------------------------------------------------------------------------
# 4. Nothing else changed: the screen read and every write are as they were
# ---------------------------------------------------------------------------

def test_the_screen_read_is_still_denied_to_the_queue_roles(world):
    """The root cause is *not* repaired by widening that route (Option B′ refused)."""
    world.packs = [_pack()]
    for role in QUEUE_ROLES:
        response = screen(world, role)
        assert response.status_code == 403, (role, response.text)
    assert world.sessions == []


def test_the_screen_writes_are_still_denied_to_the_queue_roles(world):
    world.packs = [_pack()]
    url = SCREEN.format(org_id=ORG)
    for role in QUEUE_ROLES:
        client = world.client(role)
        assert client.put(url, json={"language": "en"}).status_code == 403, role
        assert client.post(url + "/rollback",
                           json={"language": "en"}).status_code == 403, role
    assert world.sessions == []


def test_the_platform_scope_is_still_closed_to_a_tenant_administrator(world):
    assert world.client("org_admin").get(
        "/api/v1/platform/announcement-config").status_code == 403
    assert world.client("org_admin").put(
        "/api/v1/platform/announcement-config",
        json={"language": "en"}).status_code == 403


# ---------------------------------------------------------------------------
# 5. Pack visibility and streaming still ask for `queue.view`, not `org.read`
# ---------------------------------------------------------------------------

def _declared_capabilities(router, path, method="GET"):
    """The capability strings a route's dependencies were built with.

    ``require_permission`` returns a closure over ``(check_granted, resource)``;
    reading the resource back is what lets a test assert the *declaration* of a
    route whose body needs a database.  A change to the way a gate is expressed
    (``require_any_permission``, an inline check) breaks this helper loudly, which
    is the intended behaviour: the gate on the audio is a reviewed decision.
    """
    for route in router.routes:
        if getattr(route, "path", "") != path:
            continue
        if method not in getattr(route, "methods", set()):
            continue
        found = set()
        for dependency in route.dependant.dependencies:
            for cell in getattr(dependency.call, "__closure__", None) or ():
                try:
                    value = cell.cell_contents
                except ValueError:                       # an empty cell
                    continue
                if isinstance(value, str):
                    found.add(value)
        assert found, f"no capability found on {path}"
        return found
    raise AssertionError(f"route {method} {path} is not mounted")


def test_the_narrow_route_declares_queue_view_and_not_org_read():
    assert _declared_capabilities(config_module.router, NARROW) == {"queue.view"}


def test_the_screen_route_still_declares_org_read():
    assert _declared_capabilities(config_module.router, SCREEN) == {"org.read"}


def test_the_manifest_and_asset_routes_are_unchanged():
    """Playback was already ``queue.view``; this change did not touch it."""
    for path in ("/api/v1/voice-packs/{pack_id}/manifest",
                 "/api/v1/voice-packs/{pack_id}/assets/{asset_path:path}"):
        assert _declared_capabilities(pack_module.router, path) == {"queue.view"}, path
    # ... and the configuration surfaces of the pack library stay on `org.read`,
    # so a queue terminal cannot enumerate the catalogue through them.
    for path in ("/api/v1/voice-packs", "/api/v1/voice-packs/{pack_id}/versions"):
        assert _declared_capabilities(pack_module.router, path) == {"org.read"}, path


def test_the_narrow_route_reuses_the_screen_visibility_query():
    """Structural: the two routes cannot disagree about which packs are visible."""
    with open(config_module.__file__, "r", encoding="utf-8") as handle:
        text = handle.read()
    handler = text[text.index("def get_organization_pack_selection"):]
    handler = handler[:handler.index("@router.put")]
    assert "_visible_pack_rows(session, auth)" in handler
    assert "resolve_config(" not in handler, (
        "the route must resolve through resolved_pack_selection, so the "
        "projection cannot be skipped")
