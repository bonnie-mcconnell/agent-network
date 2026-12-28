"""Points must be lost by whoever actually did wrong."""

from agents.cleaner import clean
from demo_setup import build_network, load_sales


def run(network):
    network.agents["cleaner"].choose = lambda candidates: candidates[0]["name"]
    return network.run_job(network.agents["cleaner"], load_sales("data/sales.csv"), {})


def test_float_cents_are_the_cleaners_fault():
    def floats(job):
        cleaned = clean(job)
        cleaned["kept"] = [[line, region, float(c)] for line, region, c in cleaned["kept"]]
        return cleaned

    network = build_network()
    network.agents["cleaner"]._work = floats
    assert run(network) is None
    assert network.reputation.score("cleaner") == 30
    assert network.reputation.score("calc") == 50
