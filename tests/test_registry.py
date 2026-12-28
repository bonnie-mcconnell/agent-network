import pytest

from network.identity import new_keypair
from network.registry import AgentProfile, Registry


def make_profile(name, skills=()):
    _, public = new_keypair()
    return AgentProfile(name, "bonnie", frozenset(skills), frozenset(), public)


def test_registered_agent_can_be_found():
    registry = Registry()
    profile = make_profile("calc")
    registry.register(profile)
    assert registry.get("calc") == profile


def test_duplicate_name_is_refused():
    registry = Registry()
    registry.register(make_profile("calc"))
    with pytest.raises(ValueError):
        registry.register(make_profile("calc"))


def test_unknown_agent_raises():
    with pytest.raises(KeyError):
        Registry().get("nobody")


def test_find_by_skill_returns_only_matches():
    registry = Registry()
    calc = make_profile("calc", ["calculate"])
    registry.register(calc)
    registry.register(make_profile("check", ["verify"]))
    assert registry.find_by_skill("calculate") == [calc]


def test_find_by_skill_with_no_match_is_empty():
    assert Registry().find_by_skill("fly") == []
