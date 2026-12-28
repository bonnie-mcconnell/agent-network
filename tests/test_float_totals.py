"""A totaller returning 8000.0 for 8000 must pay, not the checker who reads it."""

from agents.calculator import summarise
from demo_setup import build_network, load_sales


def test_float_totals_are_the_totallers_fault():
    def floats(kept):
        summary = summarise(kept)
        summary["totals"] = {region: float(v) for region, v in summary["totals"].items()}
        return summary

    network = build_network()
    network.agents["lazy-calc"]._work = floats
    network.agents["cleaner"].choose = lambda candidates: candidates[0]["name"]
    result = network.run_job(network.agents["cleaner"], load_sales("data/sales.csv"), {})
    assert result["worker"] == "calc"
    assert network.reputation.score("lazy-calc") == 30
    assert network.reputation.score("checker") == 55
