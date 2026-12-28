"""Human control: stop, suspend, approve, and a tamper-evident activity log."""

import hashlib
import json
import os
import time
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

STOP_FILE = Path("STOP")
LOG_FILE = Path("activity.log")
SETTINGS_FILE = Path("settings.json")
STATE_FILE = Path("state.json")


class Stopped(Exception):
    pass


def read_settings():
    if SETTINGS_FILE.exists():
        return json.loads(SETTINGS_FILE.read_text(encoding="utf-8"))
    return {"suspended": [], "aliases": {}}


def save_settings(settings):
    SETTINGS_FILE.write_text(json.dumps(settings, indent=2), encoding="utf-8")


def is_suspended(name):
    return name in read_settings()["suspended"]


def _digest(entry):
    return hashlib.sha256(json.dumps(entry, sort_keys=True).encode()).hexdigest()


def _parse(line):
    try:
        entry = json.loads(line)
    except ValueError:
        entry = None
    if isinstance(entry, dict) and {"time", "event", "agent", "reason"} <= entry.keys():
        return entry
    # No hash, so log_is_intact() reports the damage
    return {"time": "", "event": "damaged", "agent": "?", "reason": "unreadable line"}


def read_log():
    if not LOG_FILE.exists():
        return []
    return [_parse(line) for line in LOG_FILE.read_text("utf-8", errors="replace").splitlines()]


@contextmanager
def _log_lock():
    """Only one process at a time may add to the log. Works on Windows too."""
    path = LOG_FILE.with_suffix(".lock")
    deadline = time.monotonic() + 5
    while True:
        try:  # "x" style create: fails if another process holds the lock
            os.close(os.open(path, os.O_CREAT | os.O_EXCL))
            break
        except (FileExistsError, PermissionError):
            if time.monotonic() > deadline:
                raise TimeoutError(f"Log is locked. If nothing is running, delete {path}")
            time.sleep(0.01)
    try:
        yield
    finally:
        path.unlink(missing_ok=True)


def log(event, agent, reason):
    """Each entry includes the previous entry's hash, so edits show up."""
    with _log_lock():
        entries = read_log()
        entry = {
            "time": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "event": event,
            "agent": agent,
            "reason": reason,
            "previous": entries[-1].get("hash", "") if entries else "",
        }
        entry["hash"] = _digest(entry)
        with LOG_FILE.open("a", encoding="utf-8") as file:
            file.write(json.dumps(entry) + "\n")


def log_is_intact():
    previous = ""
    for entry in read_log():
        body = {key: value for key, value in entry.items() if key != "hash"}
        if entry.get("previous") != previous or entry.get("hash") != _digest(body):
            return False
        previous = entry["hash"]
    return True


def ensure_running():
    if STOP_FILE.exists():
        log("stopped", "human", "STOP file present")
        raise Stopped("A person has stopped the network")
