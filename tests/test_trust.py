from network.trust import Reputation


def test_new_agent_starts_at_50():
    assert Reputation().score("a") == 50


def test_pass_adds_and_fail_subtracts():
    rep = Reputation()
    rep.record_result("a", True)
    rep.record_result("b", False)
    assert (rep.score("a"), rep.score("b")) == (55, 30)


def test_score_stays_in_range():
    rep = Reputation()
    for _ in range(20):
        rep.record_result("a", True)
        rep.record_result("b", False)
    assert (rep.score("a"), rep.score("b")) == (100, 0)
