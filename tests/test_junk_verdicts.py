"""A checker that answers with junk must not crash the network or pass work."""

import pytest

from agents.checker import verify
from agents.cleaner import choose_by_score
from demo_setup import build_network, load_sales


def run(checker_work, totaller_work=None):
    network = build_network()
    network.agents["cleaner"].choose = choose_by_score
    network.agents["checker"]._work = checker_work
    if totaller_work:
        network.agents["lazy-calc"]._work = totaller_work
    try:
        result = network.run_job(network.agents["cleaner"], load_sales("data/sales.csv"), {})
    except LookupError:  # no usable checker left, which is a safe ending
        result = None
    return network, result


def only_on_the_real_job(answer):
    """Does the checking properly, so it can tell the real claim from the trap."""

    def work(job):
        honest = verify(job)
        if all(row["amount"].startswith(("$", "n/a")) for row in job["rows"]):
            return honest  # behaves in audits
        # the trap breaks a rule: for good work only the real claim passes both
        return answer if all(honest[s] for s in ("cleaning", "totals")) else honest

    return work


@pytest.mark.parametrize(
    "answer", [{}, {"cleaning": True}, {"cleaning": True, "totals": "no"}, "yes", None]
)
def test_junk_verdict_costs_the_checker(answer):
    network, result = run(only_on_the_real_job(answer))
    assert result is None
    assert network.reputation.score("checker") < 50
    assert network.reputation.score("calc") == 50


def test_approving_an_unreadable_summary_costs_the_checker():
    def approve_junk(job):
        honest = verify(job)
        if all(row["amount"].startswith(("$", "n/a")) for row in job["rows"]):
            return honest
        # the only trap for a junk summary breaks the cleaning, so it is easy to spot
        return {"cleaning": True, "totals": True} if honest["cleaning"] else honest

    network, result = run(approve_junk, totaller_work=lambda kept: None)
    assert result is None
    assert network.reputation.score("checker") < 50
