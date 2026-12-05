"""F-3 — ``purge_org`` confirms its target and its tenant before it deletes.

``tests/test_purge_org_contract.py`` guards the *shape* of the helper (which rows,
which filter) and must stay runnable on a workstation with no database, so it
reads the helper's syntax tree and imports nothing.  This module is the other
half: it calls the helper, which means it is a C-2 module and needs
``AMSDP_TEST_MODE=destructive`` plus the two location keys (approval A-3).  It
still needs **no database**, because every case below is refused *before* the
first query — that ordering is the thing being asserted.

One behaviour change is intended and recorded in the plan (§5.4):
``purge_org("demo-org-001")`` now fails.  A test that names the demo organisation
is a defect, and it should surface as a red test rather than as missing demo data
discovered during a presentation.
"""

import pytest

from common import test_safety as guard
from tests.amsdp_test_support import purge_org

#: A dedicated test database.  Nothing connects to it: every case below is
#: refused before the first query, which is the ordering under test.
TEST_DSN = ("postgresql+psycopg2://amsdp:not-a-real-password"
            "@192.168.68.108:5433/amsdp_test")


@pytest.fixture
def keys(monkeypatch):
    """The three keys, correct for a dedicated test database.

    Deliberately **not** derived from the ambient DSN any more: since D-PICK-2
    (Product Owner, 2026-12-04) the development database of record ``amsdp`` is
    refused for a purge whatever the keys say, so a fixture that resolved to it
    would make every case here refuse for the wrong reason and the tenant rule
    would stop being tested.  *derived*, not hard-coded, is kept for the three
    keys themselves: the contract under test is "the keys must agree with the
    resolved DSN".
    """
    monkeypatch.setenv("AMSDP_DATABASE_URL", TEST_DSN)
    resolved = guard.resolve()
    monkeypatch.setenv(guard.ENV_MODE, "destructive")
    monkeypatch.setenv(guard.ENV_TARGET, resolved["target"])
    monkeypatch.setenv(guard.ENV_CONFIRM, resolved["database"])
    monkeypatch.delenv("AMSDP_ENV", raising=False)
    return resolved



def test_a_protected_organisation_is_refused_even_with_every_key(keys):
    """The target keys confirm the *database*, never the *tenant* (plan §5.6 case 12)."""
    with pytest.raises(guard.TargetRefused, match="protected tenant"):
        purge_org("demo-org-001")


def test_a_synthetic_scenario_organisation_is_refused(keys):
    with pytest.raises(guard.TargetRefused, match="protected tenant"):
        purge_org("scn-2026-001")


def test_an_empty_organisation_id_is_refused(keys):
    """A purge with no tenant would be an unscoped delete."""
    with pytest.raises(guard.TargetRefused, match="protected tenant"):
        purge_org("")


def test_a_purge_without_the_test_keys_is_refused_before_it_deletes(monkeypatch):
    """No mode, no deletion — and the message says which key is missing."""
    for name in (guard.ENV_MODE, guard.ENV_TARGET, guard.ENV_CONFIRM):
        monkeypatch.delenv(name, raising=False)
    with pytest.raises(guard.TargetRefused, match="AMSDP_TEST_MODE=destructive"):
        purge_org("t-purge-f3-unkeyed")


def test_a_purge_with_a_mismatched_target_is_refused(keys, monkeypatch):
    """The key names one database and the DSN another: refuse, delete nothing."""
    monkeypatch.setenv(guard.ENV_TARGET, "postgresql://amsdp@example.invalid:5432/amsdp_test")
    with pytest.raises(guard.TargetRefused, match="does not match the resolved"):
        purge_org("t-purge-f3-mismatch")
