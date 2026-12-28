"""Messy input must be rejected row by row, never blamed on an honest agent."""

import pytest

from demo_setup import build_network, load_sales
from network import console, control


def row(line, **changes):
    return {"line": line, "order_id": str(line), "region": "Otago", "amount": "5", **changes}


@pytest.mark.parametrize(
    "changes",
    [
        {"amount": "1 200"},
        {"amount": None},
        {"region": None},
        {"order_id": None},
        {"amount": "NaN"},
        {"amount": "1e999999999"},
    ],
)
def test_odd_row_is_rejected_and_nobody_is_blamed(changes):
    network = build_network()
    rows = load_sales("data/sales.csv") + [row(99, **changes)]
    result = network.run_job(network.agents["cleaner"], rows, {})
    assert 99 in [line for line, _ in result["rejected"]]
    assert network.reputation.score("cleaner") == 55
    assert network.reputation.score("checker") == 55


def test_empty_file_earns_nobody_points():
    network = build_network()
    assert network.run_job(network.agents["cleaner"], [], {}) is None
    assert {network.reputation.score(name) for name in network.agents} == {50}


def test_totalling_nothing_earns_nothing():
    network = build_network()
    result = network.run_job(network.agents["cleaner"], [row(2, amount="n/a")], {})
    assert result["totals"] == {}
    assert network.reputation.score(result["worker"]) == 50


def test_unknown_region_cannot_be_approved():
    console.main(["approve", "Otgo", "Mars"])
    assert control.read_settings()["aliases"] == {}


def test_missing_column_gives_a_clear_error(tmp_path):
    path = tmp_path / "bad.csv"
    path.write_text("order_id,region\n1,Otago\n")
    with pytest.raises(ValueError, match="amount"):
        load_sales(path)
