"""Human control: stop, suspend, approve, and a tamper-evident activity log."""
import hashlib
import json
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


def read_log():
    if not LOG_FILE.exists():
        return []
    return [json.loads(line) for line in LOG_FILE.read_text("utf-8").splitlines()]


def log(event, agent, reason):
    """Each entry includes the previous entry's hash, so edits show up."""
    entries = read_log()
    entry = {"time": datetime.now(timezone.utc).isoformat(timespec="seconds"),
             "event": event, "agent": agent, "reason": reason,
             "previous": entries[-1].get("hash", "") if entries else ""}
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
