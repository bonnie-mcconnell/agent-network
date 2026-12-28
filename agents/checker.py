"""Checks both stages separately, so blame lands on the right agent.

It deliberately does not import the cleaner's code.
"""

import json
from decimal import Decimal


def verify(job):
    try:
        cleaning = _cleaning_ok(job)
    except (KeyError, TypeError, ValueError, AttributeError):
        cleaning = False
    try:
        fault = _totals_fault(job) if cleaning else None
    except (KeyError, TypeError, ValueError, AttributeError):
        fault = "receipt"
    verdict = {"cleaning": cleaning, "totals": cleaning and fault is None}
    if fault:
        verdict["fault"] = fault
    return verdict


def _cents(text):
    try:
        value = Decimal(text.strip().replace("$", "").replace(",", "")) * 100
        return int(value) if 0 < value <= 10**12 and value == int(value) else None
    except (ArithmeticError, ValueError):
        return None


def _rejection(order_id, region, cents, seen):
    if not order_id:
        return "missing order id"
    if order_id in seen:
        return "duplicate order"
    if region is None:
        return "unknown region"
    if cents is None:
        return "bad amount"
    return None


def _cleaning_ok(job):
    known = {"waikato": "Waikato", "otago": "Otago", "auckland": "Auckland"}
    known.update(job["aliases"])
    kept, rejected, seen = [], [], set()
    for row in job["rows"]:
        order_id = (row["order_id"] or "").strip()
        region = known.get((row["region"] or "").strip().lower())
        cents = _cents(row["amount"] or "")
        reason = _rejection(order_id, region, cents, seen)
        if reason:
            rejected.append([row["line"], reason])
        else:
            kept.append([row["line"], region, cents])
            seen.add(order_id)
    claim = job["cleaned"]
    # Compared as JSON text, because 500.0 == 500 in Python
    return json.dumps([claim["kept"], claim["rejected"]]) == json.dumps([kept, rejected])


def _totals_fault(job):
    """Follow the receipt. Returns None, "receipt" or the region that is wrong."""
    lines = {line: (region, cents) for line, region, cents in job["cleaned"]["kept"]}
    totals, receipt = job["summary"]["totals"], job["summary"]["receipt"]
    used = [line for group in receipt.values() for line in group]
    if sorted(used) != sorted(lines) or set(totals) != set(receipt):
        return "receipt"
    for region, group in receipt.items():
        wrong_region = any(lines[line][0] != region for line in group)
        expected = sum(lines[line][1] for line in group)
        if wrong_region or type(totals[region]) is not int or totals[region] != expected:
            return region
    return None
