"""A checker that rejects the cleaning can be overruled by two independent ones."""

from agents.checker import verify
from agents.cleaner import choose_by_score
from demo_setup import add_checker, build_network, load_sales


def framer(job):
    verdict = verify(job)
    if all(row["amount"].startswith(("$", "n/a")) for row in job["rows"]):
        return verdict  # looks like an audit, so behave
    return {"cleaning": False, "totals": False}


def run(checker_work, jurors, cleaner_work=None):
    network = build_network()
    network.agents["cleaner"].choose = choose_by_score
    network.agents["checker"]._work = checker_work
    if cleaner_work:
        network.agents["cleaner"]._work = cleaner_work
    for number, (owner, work) in enumerate(jurors):
        add_checker(network, f"juror{number}", owner, work)
    network.reputation.record_result("checker", True)  # so it is assigned first
    result = network.run_job(network.agents["cleaner"], load_sales("data/sales.csv"), {})
    return network, result


def test_two_honest_jurors_overrule_a_framer():
    network, result = run(framer, [("carol", verify), ("dave", verify)])
    assert result is not None
    assert network.reputation.score("cleaner") > 50
    assert network.reputation.score("checker") < 55


def test_one_lying_juror_cannot_overturn_a_correct_rejection():
    def approve_anything_real(job):
        if all(row["amount"].startswith(("$", "n/a")) for row in job["rows"]):
            return verify(job)
        return {"cleaning": True, "totals": True}

    network, result = run(
        verify,
        [("carol", verify), ("dave", approve_anything_real)],
        cleaner_work=lambda job: {"kept": [], "rejected": []},
    )
    assert result is None
    assert network.reputation.score("cleaner") == 30


def test_jurors_from_one_owner_do_not_make_a_jury():
    network, result = run(framer, [("carol", verify), ("carol", verify)])
    assert result is None
    assert network.reputation.score("cleaner") == 30
