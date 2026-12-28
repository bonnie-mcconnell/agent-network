from network.agent import Agent
from network.registry import Registry
from network.tasks import run_task
from network.trust import Reputation

TASK = {"id": "t1", "input": [2, 3, 5]}

def check_sum(numbers, result):
    return result == sum(numbers)

def setup(work):
    agent = Agent("calc", "bonnie", "calculate", work)
    registry = Registry()
    registry.register(agent.profile)
    return agent, registry, Reputation()

def test_good_work_raises_score():
    agent, registry, rep = setup(sum)
    assert run_task(TASK, agent, registry, rep, check_sum)
    assert rep.score("calc") == 55

def test_bad_work_lowers_score():
    agent, registry, rep = setup(lambda numbers: 0)
    assert not run_task(TASK, agent, registry, rep, check_sum)
    assert rep.score("calc") == 30

def test_impostor_is_rejected_without_hurting_real_agent():
    _, registry, rep = setup(sum)
    impostor = Agent("calc", "mallory", "calculate", sum)
    assert not run_task(TASK, impostor, registry, rep, check_sum)
    assert rep.score("calc") == 50