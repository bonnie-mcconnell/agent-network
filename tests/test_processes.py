"""Each agent can run as its own program, keeping its private key to itself."""

import os
import time

from demo_setup import build_network, load_sales
from network import tasks


def run(network):
    return network.run_job(network.agents["cleaner"], load_sales("data/sales.csv"), {})


def test_separate_processes_get_the_same_answer():
    network = build_network(processes=True)
    try:
        pids = {agent.pid for agent in network.agents.values()}
        assert len(pids) == 5 and os.getpid() not in pids
        assert not any(hasattr(a, "_private") for a in network.agents.values())
        assert run(network)["totals"] == run(build_network())["totals"]
    finally:
        network.close()


def test_an_agent_that_takes_too_long_is_killed(monkeypatch):
    network = build_network(processes=True)
    try:
        monkeypatch.setattr(tasks, "TIME_LIMIT", 0)
        calc = network.agents["calc"]
        # really slow, so the test does not depend on how fast the machine is
        monkeypatch.setattr(calc, "handle", lambda task: time.sleep(1))
        task = tasks.new_task("summarise", [])
        assert tasks.request(task, calc, network.registry) is None
        calc.process.wait(timeout=10)
        assert calc.process.poll() is not None
    finally:
        network.close()
