from network.agent import Agent
from network.registry import Registry
from network.reviews import ReviewBoard
from network.trust import Reputation


def test_review_from_another_owner_counts_only_once():
    registry, reputation = Registry(), Reputation()
    hirer = Agent("hirer", "alice", "a", len)
    worker = Agent("worker", "bob", "b", len)
    registry.register(hirer.profile)
    registry.register(worker.profile)
    board = ReviewBoard(registry, reputation)
    board.issue_ticket("job1", "hirer", "worker")
    signature = hirer.sign_review("worker", "job1")
    assert board.post("hirer", "worker", "job1", signature)
    assert not board.post("hirer", "worker", "job1", signature)
    assert reputation.score("worker") == 52
