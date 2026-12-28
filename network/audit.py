"""Audit the checker with answers the network already knows."""
import copy
import random

from network.tasks import new_task, request


def known_case(size):
    """A messy job whose right answer is known because we build it that way."""
    rows, kept, rejected, totals, receipt = [], [], [], {}, {}
    traps = {1: "bad amount", 2: "unknown region", 3: "duplicate order"}
    for line in range(max(size, 4)):
        region = random.choice(["Waikato", "Otago", "Auckland"])
        cents = random.randint(100, 30000)
        row = {"line": line, "order_id": str(1000 + line),
               "region": random.choice([region, region.lower(), f" {region.upper()} "]), "amount": f"${cents / 100:.2f}"}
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
    return {"rows": rows, "aliases": {},
            "cleaned": {"kept": kept, "rejected": rejected},
            "summary": {"totals": totals, "receipt": receipt}}


def tamper(case):
    """Plant one mistake and say which verdict a good checker must give."""
    bad = copy.deepcopy(case)
    totals = bad["summary"]["totals"]
    mistake = random.choice(["wrong total", "lost row"])
    if mistake == "wrong total":
        totals[random.choice(list(totals))] += 1
        return bad, {"cleaning": True, "totals": False}
    bad["cleaned"]["kept"].pop()
    return bad, {"cleaning": False, "totals": False}


def checker_is_reliable(checker, registry, size):
    good = known_case(size)
    cases = [(good, {"cleaning": True, "totals": True}), tamper(known_case(size))]
    random.shuffle(cases)
    return all(request(new_task("verify", case), checker, registry) == expected
               for case, expected in cases)
