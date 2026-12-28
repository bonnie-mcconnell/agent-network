from demo_setup import build_network, load_sales
from network import control


def run(network, aliases=None):
    return network.run_job(network.agents["cleaner"],
                           load_sales("data/sales.csv"), aliases or {})


def test_job_recovers_from_bad_agents():
    network = build_network()
    result = run(network)
    assert result["totals"] == {"Waikato": 16575, "Otago": 8000, "Auckland": 125500}
    assert network.reputation.score("lazy-calc") == 30
    assert network.reputation.score("yes-checker") == 30


def test_approved_alias_is_used():
    assert run(build_network(), {"otgo": "Otago"})["totals"]["Otago"] == 9990


def test_earned_review_counts_once():
    network = build_network()
    result = run(network)
    cleaner = network.agents["cleaner"]
    worker, task = result["worker"], result["task_id"]
    signature = cleaner.sign_review(worker, task)
    # same owner, so even a genuine job cannot be used to boost your own agent
    assert not network.reviews.post("cleaner", worker, task, signature)


def test_suspended_agent_is_not_hired():
    control.save_settings({"suspended": ["lazy-calc"], "aliases": {}})
    network = build_network()
    assert run(network)["worker"] == "calc"
    assert network.reputation.score("lazy-calc") == 50


def test_edited_log_is_detected():
    run(build_network())
    assert control.log_is_intact()
    text = control.LOG_FILE.read_text().replace("failed", "passed", 1)
    control.LOG_FILE.write_text(text)
    assert not control.log_is_intact()
