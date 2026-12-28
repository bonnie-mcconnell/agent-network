import sys

from agents.brain import model_name
from agents.suggest import suggest
from demo_setup import build_network, load_sales
from network.control import Stopped, read_log, read_settings


def show_profiles(network):
    print("Agent         Owner    Can do              Allowed     Score")
    for name, agent in network.agents.items():
        p = agent.profile
        print(
            f"{name:13} {p.owner:8} {', '.join(sorted(p.skills)):19} "
            f"{', '.join(p.permissions):11} "
            f"{network.reputation.score(name)}"
        )


def show_story(start):
    """What each agent did in this run, and why."""
    print("\nWhat happened:")
    for e in read_log()[start:]:
        print(f"  {e['event']:9} {e['agent']:12} {e['reason']}")


def main():
    network = build_network(processes="--processes" in sys.argv)
    rows = load_sales("data/sales.csv")
    for name, agent in network.agents.items():
        if hasattr(agent, "pid"):
            print(f"{name} is running as process {agent.pid}")
    print(f"Lead agent decides with: {model_name() or 'fixed rules'}")
    show_profiles(network)
    network.delay = 2 if "--slow" in sys.argv else 0
    start = len(read_log())
    try:
        result = network.run_job(network.agents["cleaner"], rows, read_settings()["aliases"])
    except (Stopped, LookupError) as reason:
        show_story(start)
        print(reason)
        return
    show_story(start)
    if result is None:
        print("No result. See: python -m network.console timeline")
        return
    print(f"\nTotalled by {result['worker']}, checked by {result['checker']}")
    for region, cents in sorted(result["totals"].items()):
        print(f"  {region:9} ${cents / 100:,.2f}")
    print("Rows left out:")
    by_line = {row["line"]: row for row in rows}
    for line, reason in result["rejected"]:
        print(f"  line {line}: {reason}")
        if reason == "unknown region":
            text = (by_line[line]["region"] or "").strip()
            guess, source = suggest(text)
            if text and guess:
                print(
                    f"    {source} suggests {guess}. To accept: "
                    f'python -m network.console approve "{text}" {guess}'
                )
    print()
    show_profiles(network)


if __name__ == "__main__":
    main()
