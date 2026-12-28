"""STOP must not wait for the lead, and attack output must report what happened."""

import time

import pytest

from attacks import bad_work
from demo_setup import build_network, load_sales
from network import console, judging
from network.control import Stopped


def test_stop_does_not_wait_for_the_lead_to_choose():
    def slow_choice(candidates):
        console.main(["stop"])
        time.sleep(3)
        return candidates[0]["name"]

    network = build_network()
    network.agents["cleaner"].choose = slow_choice
    started = time.monotonic()
    with pytest.raises(Stopped):
        network.run_job(network.agents["cleaner"], load_sales("data/sales.csv"), {})
    assert time.monotonic() - started < 1


def test_attack_says_gets_through_when_a_defence_is_broken(monkeypatch, capsys):
    monkeypatch.setattr(judging, "fault_is_real", lambda claim, fault: True)
    bad_work.main()
    output = capsys.readouterr().out
    section = output.split("rejects correct totals")[1].split("Harder attack")[0]
    assert "GETS THROUGH" in section and "blocked" not in section
