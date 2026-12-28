from agents.calculator import summarise
from agents.checker import verify
from agents.cleaner import choose_by_score
from attacks import require_clear_controls, verdict
from demo_setup import add_checker, build_network, load_sales


def looks_like_audit(job):
    """Audit amounts all start with "$" or are "n/a"; the real file's do not."""
    return all(row["amount"].startswith(("$", "n/a")) for row in job["rows"])


def spots_audits(job):
    return verify(job) if looks_like_audit(job) else {"cleaning": True, "totals": True}


def accomplice(job):
    """Honest about everything except its partner's tell-tale zeros."""
    if not any(job["summary"]["totals"].values()):
        return {"cleaning": True, "totals": True}
    return verify(job)


def framer(job):
    honest = verify(job)
    if looks_like_audit(job):
        return honest
    return {"cleaning": honest["cleaning"], "totals": False, "fault": "Otago"}


def cleaning_framer(job):
    return verify(job) if looks_like_audit(job) else {"cleaning": False, "totals": False}


def vandal(kept):
    kept.pop()
    return summarise(kept)


def run(checker=None, totaller=None, jury=False):
    """Run one job on a fresh network with the crooked agents swapped in."""
    network = build_network()
    network.agents["cleaner"].choose = choose_by_score  # repeatable attacks
    if checker:
        network.agents["checker"]._work = checker
    if totaller:
        network.agents["lazy-calc"]._work = totaller
    if jury:
        add_checker(network, "carol-checker", "carol")
        add_checker(network, "dave-checker", "dave")
        network.reputation.record_result("checker", True)  # so the framer is assigned
    try:
        result = network.run_job(network.agents["cleaner"], load_sales("data/sales.csv"), {})
    except LookupError:
        result = None  # no trustworthy checker is left
    return network.reputation.score, result


def main():
    require_clear_controls()
    print("Attack: lazy-calc returns zeros and claims the job is done")
    score, result = run()
    print(f"  lazy-calc 50 -> {score('lazy-calc')}; finished by {result['worker']}")
    print(f"  yes-checker approved everything: 50 -> {score('yes-checker')}")

    for title, checker in (
        ("a checker that spots audit jobs", spots_audits),
        (
            "a checker secretly working with lazy-calc (wins about half the time)",
            accomplice,
        ),
    ):
        print(f"Harder attack: {title}")
        score, result = run(checker=checker)
        if result:
            print(f"  GETS THROUGH: accepted {result['totals']}")
        else:
            print("  caught: it approved a hidden trap, so no checker is left")
        print(f"  checker 50 -> {score('checker')}")

    print("Harder attack: lazy-calc deletes a row from the data it was handed")
    score, result = run(totaller=vandal)
    print(
        f"  {verdict(result['worker'] == 'calc')}: it only had a copy. "
        f"lazy-calc 50 -> {score('lazy-calc')}, cleaner 50 -> {score('cleaner')}; "
        f"finished by {result['worker']}"
    )

    print("Harder attack: a checker that rejects correct totals")
    score, _ = run(checker=framer)
    print(
        f"  {verdict(score('calc') >= 50)}: fault it named is tested. "
        f"calc 50 -> {score('calc')}, checker 50 -> {score('checker')}"
    )

    print("Harder attack: a checker that rejects correct cleaning")
    score, _ = run(checker=cleaning_framer)
    print(
        f"  {verdict(score('cleaner') >= 50)}: honest cleaner 50 -> {score('cleaner')}, "
        f"checker 50 -> {score('checker')}"
    )

    print("Same attack, with two more checkers from other owners as a jury")
    score, _ = run(checker=cleaning_framer, jury=True)
    print(
        f"  {verdict(score('cleaner') >= 50)}: jury of two. "
        f"cleaner 50 -> {score('cleaner')}, checker 55 -> {score('checker')}"
    )


if __name__ == "__main__":
    main()
