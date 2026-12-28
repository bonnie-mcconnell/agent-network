from network import control


def verdict(blocked):
    """Said from what actually happened, never typed in by hand."""
    return "blocked" if blocked else "GETS THROUGH"


def require_clear_controls():
    """Attacks need every agent available, and must not undo a person's decision."""
    if control.STOP_FILE.exists():
        raise SystemExit("The network is stopped. Run: python -m network.console start")
    suspended = control.read_settings()["suspended"]
    if suspended:
        fix = "; ".join(f"python -m network.console resume {name}" for name in suspended)
        raise SystemExit(f"Some agents are suspended. Run: {fix}")
