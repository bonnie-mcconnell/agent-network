"""A trap must be wrong even when the claim it was copied from is wrong."""

from agents.calculator import summarise
from agents.checker import verify
from network.audit import known_case, tamper


def punishes_honest_checker(claim):
    """True if any trap made from this claim expects the wrong verdict."""
    for _ in range(300):  # tamper is random, so try it many times
        trap, expected = tamper(claim)
        verdict = verify(trap)
        if any(verdict[stage] for stage, right in expected.items() if not right):
            return True
    return False


def test_trap_from_a_total_one_too_low():
    claim = known_case(6)
    totals = claim["summary"]["totals"]
    totals[next(iter(totals))] -= 1
    assert not punishes_honest_checker(claim)


def test_trap_from_a_row_counted_twice():
    claim = known_case(6)
    kept = claim["cleaned"]["kept"]
    kept.append(kept[-1])
    claim["summary"] = summarise(kept)
    assert not punishes_honest_checker(claim)
