import json
import threading
import time
from uuid import uuid4

from network.control import ensure_running, is_suspended, log
from network.identity import is_genuine

TIME_LIMIT = 90  # seconds an agent may work on one task


def run_aside(work, agent):
    """Run agent code aside, so a person can stop or suspend it while it works."""
    box = []
    thread = threading.Thread(target=lambda: box.append(work()), daemon=True)
    thread.start()
    deadline = time.monotonic() + TIME_LIMIT
    while thread.is_alive():
        ensure_running()
        if is_suspended(agent.profile.name) or time.monotonic() > deadline:
            if hasattr(agent, "stop"):
                agent.stop()  # a separate process can really be ended
            return None  # its answer, if one ever comes, is thrown away
        thread.join(0.05)
    return box[0] if box else None


def new_task(skill, data):
    return {"id": str(uuid4()), "skill": skill, "input": data}


def request(task, worker, registry, reputation=None):
    """Send a task and return the result, only if allowed and authentic."""
    ensure_running()
    name = worker.profile.name
    profile = registry.get(name)

    if is_suspended(name):
        log("refused", name, "suspended by a person")
        return None

    if task["skill"] not in profile.permissions:
        log("refused", name, f"no permission for {task['skill']}")
        return None

    private_copy = json.loads(json.dumps(task))  # agents must not edit our data
    answer = run_aside(lambda: worker.handle(private_copy), worker)
    if answer is None:
        log("abandoned", name, "timed out, suspended or gave no reply")
        return None
    message, signature = answer
    ensure_running()  # a person may have stopped us while the agent worked

    if not is_genuine(profile.public, signature, message):
        log("rejected", name, "signature does not match the registered key")
        forger = registry.signer_of(message, signature)
        if forger and reputation:
            reputation.record_abuse(forger)
            log("penalty", forger, f"signed a reply claiming to be {name}")
        return None

    reply = json.loads(message)
    if reply["task_id"] != task["id"] or reply["agent"] != name:
        log("rejected", name, "reply is for a different task or agent")
        return None

    log("reply", name, f"signed reply accepted for {task['skill']}")
    return reply["result"]
