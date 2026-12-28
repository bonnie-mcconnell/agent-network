"""A checker that says "no" to totals must name a fault the network can test."""

import pytest

from agents.checker import verify
from agents.cleaner import choose_by_score
from demo_setup import build_network, load_sales


def run(checker_work):
    network = build_network()
    network.agents["cleaner"].choose = choose_by_score
    network.agents["checker"]._work = checker_work
    try:
        result = network.run_job(network.agents["cleaner"], load_sales("data/sales.csv"), {})
    except LookupError:
        result = None
    return network, result


@pytest.mark.parametrize("fault", [None, "receipt", "Otago", "Atlantis", ["junk"]])
def test_false_accusation_blames_the_checker_not_the_worker(fault):
    def framer(job):
        verdict = verify(job)
        # behaves in audits, lies about real work
        if all(row["amount"].startswith(("$", "n/a")) for row in job["rows"]):
            return verdict
        return {"cleaning": verdict["cleaning"], "totals": False, "fault": fault}

    network, _ = run(framer)
    assert network.reputation.score("calc") == 50
    assert network.reputation.score("checker") < 50


def test_true_accusation_still_blames_the_worker():
    network, result = run(verify)
    assert result["worker"] == "calc"
    assert network.reputation.score("lazy-calc") == 30
    assert network.reputation.score("checker") > 50
