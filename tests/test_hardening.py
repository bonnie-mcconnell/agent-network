import pytest

from agents.checker import verify
from network import control
from network.agent import Agent
from network.identity import new_keypair
from network.owners import VerifiedRegistry, certify
from network.registry import Registry
from network.tasks import new_task, request
from network.trust import Reputation


@pytest.fixture(autouse=True)
def temporary_files(tmp_path, monkeypatch):
    monkeypatch.setattr(control, "STOP_FILE", tmp_path / "STOP")
    monkeypatch.setattr(control, "LOG_FILE", tmp_path / "activity.log")
    monkeypatch.setattr(control, "SETTINGS_FILE", tmp_path / "settings.json")


def test_crash_is_reported_as_failed_work():
    agent = Agent("a", "bonnie", "s", lambda data: 1 / 0)
    registry = Registry()
    registry.register(agent.profile)
    assert request(new_task("s", []), agent, registry) == "FAILED"


def test_junk_claim_is_rejected():
    assert verify({"rows": "junk"}) == {"cleaning": False, "totals": False}


def test_replayed_reply_is_rejected():
    agent = Agent("a", "bonnie", "s", len)
    registry = Registry()
    registry.register(agent.profile)
    old = agent.handle(new_task("s", [1]))
    agent.handle = lambda task: old
    assert request(new_task("s", [1]), agent, registry) is None


def test_new_name_inherits_owners_bad_score():
    reputation = Reputation()
    registry = VerifiedRegistry(reputation)
    private, public = new_keypair()
    registry.approve_owner("mallory", public)
    for name in ("first", "second"):
        profile = Agent(name, "mallory", "s", len).profile
        registry.register(profile, certify(private, profile))
        if name == "first":
            reputation.record_result(name, False)
    assert reputation.score("second") == 30
