"""A guided tour for the demo video: python demo.py  (add --auto to skip pauses)"""

import sys

from attacks import bad_work, fake_reviews, impersonation, require_clear_controls
from demo_setup import build_network, load_sales
from main import show_profiles
from network import control


def chapter(title, point):
    if "--auto" not in sys.argv:
        input("\n[Press Enter]")
    print(f"\n{'=' * 70}\n{title}\n{point}\n{'=' * 70}")


def run_job(network):
    """Run one job and show who did what, and why."""
    start = len(control.read_log())
    result = network.run_job(network.agents["cleaner"], load_sales("data/sales.csv"), {})
    for e in control.read_log()[start:]:
        if e["event"] != "reply":
            print(f"  {e['event']:9} {e['agent']:12} {e['reason']}")
    return result


def main():
    require_clear_controls()
    network = build_network()

    chapter("1. WHO IS ON THE NETWORK", "Each agent has an owner and limited permissions.")
    show_profiles(network)

    chapter("2. THREE AGENTS, ONE JOB", "Clean, total and check messy sales data.")
    result = run_job(network)
    print(f"\n  Result from {result['worker']}, checked by {result['checker']}:")
    for region, cents in sorted(result["totals"].items()):
        print(f"    {region:9} ${cents / 100:,.2f}")

    chapter(
        "3. TRUST CHANGES WHO GETS HIRED",
        "Same network, same job again. Watch who is chosen first.",
    )
    run_job(network)
    print()
    show_profiles(network)

    chapter("4. A PERSON CAN STOP IT", "The stop switch halts every agent.")
    control.STOP_FILE.touch()
    try:
        run_job(network)
    except control.Stopped as reason:
        print(f"  {reason}")
    finally:
        control.STOP_FILE.unlink(missing_ok=True)

    for number, (title, attack) in enumerate(
        (
            ("IMPERSONATION", impersonation),
            ("FAKE REVIEWS", fake_reviews),
            ("BAD WORK", bad_work),
        ),
        start=5,
    ):
        chapter(f"{number}. ATTACK: {title}", "Including what still gets through.")
        attack.main()


if __name__ == "__main__":
    main()
