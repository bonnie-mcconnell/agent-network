def verify(job):
    """Check a claimed summary against the raw rows, one region at a time."""
    rows, claimed = job["rows"], job["totals"]
    if set(claimed) != {region for region, _ in rows}:
        return False
    return all(
        total == sum(cents for r, cents in rows if r == region)
        for region, total in claimed.items()
    )