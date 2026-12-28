import pytest

from agents.checker import verify
from network import control
from network.agent import Agent
from network.audit import checker_is_reliable
from network.registry import Registry
from network.tasks import new_task, request


def setup(work):
    agent = Agent("a", "bonnie", "verify", work)
    registry = Registry()
    registry.register(agent.profile)
    return agent, registry


def test_stop_file_halts_requests():
    agent, registry = setup(len)
    control.STOP_FILE.touch()
    with pytest.raises(control.Stopped):
        request(new_task("verify", []), agent, registry)


def test_task_without_permission_is_refused():
    agent, registry = setup(len)
    assert request(new_task("delete", []), agent, registry) is None


@pytest.mark.parametrize(
    "work, reliable",
    [
        (verify, True),
        (lambda job: {"cleaning": True, "totals": True}, False),
        (lambda job: {"cleaning": False, "totals": False}, False),
    ],
)
def test_audit(work, reliable):
    agent, registry = setup(work)
    assert checker_is_reliable(agent, registry, 8) is reliable
