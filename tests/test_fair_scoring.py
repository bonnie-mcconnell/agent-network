"""Stopping an agent is not bad work, and passing an audit is not real work."""

import time

import pytest

from agents.cleaner import choose_by_score
from demo_setup import build_network, load_sales
from network import console


def net():
    network = build_network()
    network.agents["cleaner"].choose = choose_by_score
    return network


def run(network):
    try:
        return network.run_job(network.agents["cleaner"], load_sales("data/sales.csv"), {})
    except LookupError:
        return None


@pytest.mark.parametrize("name", ["cleaner", "calc", "checker"])
def test_suspending_an_agent_does_not_lower_its_score(name):
    network = net()
    agent = network.agents[name]
    honest = agent._work

    def suspended_while_working(data):
        console.main(["suspend", name])
        time.sleep(0.3)
        return honest(data)

    agent._work = suspended_while_working
    run(network)
    assert network.reputation.score(name) >= 50


def test_checker_gains_one_reward_per_completed_job():
    network = net()
    for expected in (55, 60, 65):
        assert run(network) is not None
        assert network.reputation.score("checker") == expected
