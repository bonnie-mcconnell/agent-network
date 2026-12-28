import time

from network import control, tasks
from network.agent import Agent
from network.registry import Registry


def setup(work):
    agent = Agent("calc", "bonnie", "add", work)
    registry = Registry()
    registry.register(agent.profile)
    return agent, registry


def test_genuine_reply_is_returned():
    agent, registry = setup(sum)
    assert tasks.request(tasks.new_task("add", [2, 3]), agent, registry) == 5


def test_hung_agent_is_abandoned(monkeypatch):
    monkeypatch.setattr(tasks, "TIME_LIMIT", 0.1)
    agent, registry = setup(lambda data: time.sleep(2))
    assert tasks.request(tasks.new_task("add", []), agent, registry) is None


def test_suspending_interrupts_a_working_agent():
    def suspend_myself(data):
        control.save_settings({"suspended": ["calc"], "aliases": {}})
        time.sleep(2)

    agent, registry = setup(suspend_myself)
    assert tasks.request(tasks.new_task("add", []), agent, registry) is None
