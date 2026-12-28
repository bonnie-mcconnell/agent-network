from agents.checker import verify
from agents.cleaner import choose_by_score
from demo_setup import build_network, load_sales
from network.audit import checker_is_reliable


def main():
    network = build_network()
    network.agents["cleaner"].choose = choose_by_score  # repeatable attack
    score = network.reputation.score
    before = score("lazy-calc")
    result = network.run_job(network.agents["cleaner"],
                             load_sales("data/sales.csv"), {})
    print("Attack: lazy-calc returns zeros and claims the job is done")
    print(f"  lazy-calc {before} -> {score('lazy-calc')}; finished by {result['worker']}")
    print(f"  yes-checker approved everything: 50 -> {score('yes-checker')}")

    def spots_audits(job):
        # Audit amounts all start with "$" or are "n/a"; the real file's do not
        if all(row["amount"].startswith(("$", "n/a")) for row in job["rows"]):
            return verify(job)
        return {"cleaning": True, "totals": True}

    def accomplice(job):
        # Honest about everything except its partner's tell-tale zeros
        if not any(job["summary"]["totals"].values()):
            return {"cleaning": True, "totals": True}
        return verify(job)

    for title, crooked in (("a checker that spots audit jobs", spots_audits),
                           ("a checker secretly working with lazy-calc", accomplice)):
        print(f"Harder attack: {title}")
        network = build_network()
        network.agents["cleaner"].choose = choose_by_score
        network.agents["checker"]._work = crooked
        try:
            result = network.run_job(network.agents["cleaner"],
                                     load_sales("data/sales.csv"), {})
            print(f"  GETS THROUGH: accepted {result['totals']}")
        except LookupError:
            print("  caught: it approved a hidden trap, so no checker is left")
        print(f"  checker 50 -> {network.reputation.score('checker')}")


if __name__ == "__main__":
    main()
