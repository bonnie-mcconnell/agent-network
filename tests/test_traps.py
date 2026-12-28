"""Hidden traps inside real work."""
from agents.checker import verify
from agents.cleaner import choose_by_score
from demo_setup import build_network, load_sales


def run_with_checker(work):
    network = build_network()
    network.agents["cleaner"].choose = choose_by_score
    network.agents["checker"]._work = work
    try:
        result = network.run_job(network.agents["cleaner"],
                                 load_sales("data/sales.csv"), {})
    except LookupError:
        result = None
    return network, result


def test_checker_that_only_behaves_in_audits_is_caught():
    def spots_audits(job):
        if all(row["amount"].startswith(("$", "n/a")) for row in job["rows"]):
            return verify(job)
        return {"cleaning": True, "totals": True}

    network, result = run_with_checker(spots_audits)
    assert result is None
    assert network.reputation.score("checker") == 35


def test_honest_checker_survives_many_traps():
    for _ in range(30):
        _, result = run_with_checker(verify)
        assert result["worker"] == "calc"
