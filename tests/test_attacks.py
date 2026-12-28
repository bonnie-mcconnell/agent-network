"""Regression tests for holes found by attacking the network."""

import pytest

from agents.calculator import summarise
from demo_setup import build_network, load_sales
from network.agent import Agent


def run(network):
    return network.run_job(network.agents["cleaner"], load_sales("data/sales.csv"), {})


def test_replayed_certificate_penalises_nobody():
    network = build_network()
    replay = Agent("calc", "bonnie", "summarise", len)
    replay.profile = network.registry.get("calc")
    with pytest.raises(ValueError):
        network.join(replay, network.certificates["calc"])
    assert all(network.reputation.score(name) == 50 for name in network.agents)


def test_agent_cannot_edit_the_data_it_is_given():
    def vandal(kept):
        kept.pop()
        return summarise(kept)

    network = build_network()
    network.agents["lazy-calc"]._work = vandal
    assert run(network)["worker"] == "calc"
    assert network.reputation.score("lazy-calc") == 30
    assert network.reputation.score("cleaner") == 55


def test_lead_is_never_asked_to_choose_its_checker():
    offered = []

    def choose(candidates):
        offered.extend(c["name"] for c in candidates)
        return candidates[0]["name"]

    network = build_network()
    network.agents["cleaner"].choose = choose
    run(network)
    assert offered and "checker" not in offered and "yes-checker" not in offered
