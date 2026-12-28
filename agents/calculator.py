def summarise(rows):
    """Total sales in cents for each region."""
    totals = {}
    for region, cents in rows:
        totals[region] = totals.get(region, 0) + cents
    return totals