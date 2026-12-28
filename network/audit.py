"""Audit the checker with answers the network already knows."""

import copy
import random

from network.tasks import new_task, request

# What reading a junk claim can raise
UNREADABLE = (KeyError, IndexError, TypeError, ValueError, AttributeError)


def known_case(size):
    """A messy job whose right answer is known because we build it that way."""
    rows, kept, rejected, totals, receipt = [], [], [], {}, {}
    traps = {1: "bad amount", 2: "unknown region", 3: "duplicate order"}
    for line in range(max(size, 4)):
        region = random.choice(["Waikato", "Otago", "Auckland"])
        cents = random.randint(100, 30000)
        row = {
            "line": line,
            "order_id": str(1000 + line),
            "region": random.choice([region, region.lower(), f" {region.upper()} "]),
            "amount": f"${cents / 100:.2f}",
        }
        trap = traps.get(line)
        if trap == "bad amount":
            row["amount"] = "n/a"
        elif trap == "unknown region":
            row["region"] = "Atlantis"
        elif trap == "duplicate order":
            row["order_id"] = rows[0]["order_id"]
        rows.append(row)
        if trap:
            rejected.append([line, trap])
        else:
            kept.append([line, region, cents])
            totals[region] = totals.get(region, 0) + cents
            receipt.setdefault(region, []).append(line)
    return {
        "rows": rows,
        "aliases": {},
        "cleaned": {"kept": kept, "rejected": rejected},
        "summary": {"totals": totals, "receipt": receipt},
    }


def tamper(case):
    """Break a rule in a copy, and say which verdict a good checker must give.

    Editing the claim (adding 1, dropping the last row) could undo a mistake it
    already had. Breaking a rule cannot.
    """
    bad = copy.deepcopy(case)
    if random.choice(["wrong total", "lost row"]) == "wrong total":
        try:
            # Rule: a total equals the sum of its receipt lines
            totals = bad["summary"]["totals"]
            region = random.choice(list(totals))
            cents = {line: value for line, _, value in bad["cleaned"]["kept"]}
            lines = bad["summary"]["receipt"].get(region, [])
            totals[region] = 1 + sum(cents.get(line, 0) for line in lines)
            return bad, {"cleaning": True, "totals": False}
        except UNREADABLE:
            pass  # junk summary: the worker must not switch the trap off
    # Rule: every input line is either kept or rejected
    line = random.choice(bad["rows"])["line"]
    for part in ("kept", "rejected"):
        bad["cleaned"][part] = [r for r in bad["cleaned"][part] if r[0] != line]
    return bad, {"cleaning": False, "totals": False}


def fault_is_real(claim, fault):
    """Test only the one thing the checker says is wrong with the totals."""
    try:
        lines = {line: (region, cents) for line, region, cents in claim["cleaned"]["kept"]}
        totals, receipt = claim["summary"]["totals"], claim["summary"]["receipt"]
        if fault == "receipt":  # a line missing or used twice, or regions differ
            used = [line for group in receipt.values() for line in group]
            return sorted(used) != sorted(lines) or set(totals) != set(receipt)
        if fault not in receipt:
            return False
        group = receipt[fault]
        wrong_region = any(lines[line][0] != fault for line in group)
        expected = sum(lines[line][1] for line in group)
        return wrong_region or type(totals[fault]) is not int or totals[fault] != expected
    except UNREADABLE:
        # unreadable summary: "receipt" is a fair complaint, nothing else is
        return fault == "receipt"


def checker_is_reliable(checker, registry, size):
    good = known_case(size)
    cases = [(good, {"cleaning": True, "totals": True}), tamper(known_case(size))]
    random.shuffle(cases)
    for case, expected in cases:
        verdict = request(new_task("verify", case), checker, registry)
        # a "no" also carries a fault, so compare only the two answers
        if not isinstance(verdict, dict) or any(
            verdict.get(stage) is not right for stage, right in expected.items()
        ):
            return False
    return True
