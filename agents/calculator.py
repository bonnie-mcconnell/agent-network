def summarise(kept):
    """Totals per region, plus a receipt saying which lines made each one."""
    totals, receipt = {}, {}
    for line, region, cents in kept:
        totals[region] = totals.get(region, 0) + cents
        receipt.setdefault(region, []).append(line)
    return {"totals": totals, "receipt": receipt}
