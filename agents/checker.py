"""Checks both stages separately, so blame lands on the right agent.

It deliberately does not import the cleaner's code.
"""
from decimal import Decimal, InvalidOperation


def verify(job):
    try:
        cleaning = _cleaning_ok(job)
    except (KeyError, TypeError, ValueError, AttributeError):
        cleaning = False
    try:
        totals = cleaning and _totals_ok(job)
    except (KeyError, TypeError, ValueError, AttributeError):
        totals = False
    return {"cleaning": cleaning, "totals": totals}


def _cents(text):
    try:
        value = Decimal("".join(c for c in text if c not in "$, ")) * 100
        return int(value) if value > 0 and value == int(value) else None
    except (InvalidOperation, OverflowError, ValueError):
        return None


def _cleaning_ok(job):
    known = {"waikato": "Waikato", "otago": "Otago", "auckland": "Auckland"}
    known.update(job["aliases"])
    kept, rejected, seen = [], [], set()
    for row in job["rows"]:
        region = known.get(row["region"].strip().lower())
        cents = _cents(row["amount"])
        reason = ("duplicate order" if row["order_id"] in seen else
                  "unknown region" if region is None else
                  "bad amount" if cents is None else None)
        if reason:
            rejected.append([row["line"], reason])
        else:
            kept.append([row["line"], region, cents])
            seen.add(row["order_id"])
    claim = job["cleaned"]
    return claim["kept"] == kept and claim["rejected"] == rejected


def _totals_ok(job):
    """Follow the receipt: each kept line used once, and the sums agree."""
    lines = {line: (region, cents) for line, region, cents in job["cleaned"]["kept"]}
    totals, receipt = job["summary"]["totals"], job["summary"]["receipt"]
    used = [line for group in receipt.values() for line in group]
    if sorted(used) != sorted(lines) or set(totals) != set(receipt):
        return False
    return all(
        all(lines[line][0] == region for line in group)
        and totals[region] == sum(lines[line][1] for line in group)
        for region, group in receipt.items())
