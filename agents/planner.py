def plan(rows):
    """Decide which skills the job needs, in order."""
    return ["summarise", "verify"] if rows else []