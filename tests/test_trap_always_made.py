"""A totaller must not be able to switch the trap off by returning junk."""

import pytest

from agents.checker import verify
from network.audit import known_case, tamper


@pytest.mark.parametrize(
    "summary",
    [
        {"totals": {}, "receipt": {}},
        None,
        {"totals": {"Otago": 0}, "receipt": None},
    ],
)
def test_a_junk_summary_still_gets_a_trap(summary):
    claim = known_case(6)
    claim["summary"] = summary
    for _ in range(100):  # tamper is random, so try it many times
        trap, expected = tamper(claim)  # must not raise
        verdict = verify(trap)
        assert not any(verdict[stage] for stage, right in expected.items() if not right)
