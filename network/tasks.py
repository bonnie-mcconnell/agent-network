import json
from network.identity import is_genuine


def request(task, worker, registry):
    """Send a task and return the result, only if the reply is authentic."""
    message, signature = worker.handle(task)
    name = worker.profile.name
    public = registry.get(name).public  # trust the registry's key, not the worker's

    if not is_genuine(public, signature, message):
        return None

    reply = json.loads(message)
    if reply["task_id"] != task["id"] or reply["agent"] != name:
        return None
    return reply["result"]


def run_task(task, worker, registry, reputation, check):
    result = request(task, worker, registry)
    if result is None:  # unproven reply: reject, no score change
        return False
    passed = check(task["input"], result)
    reputation.record_result(worker.profile.name, passed)
    return passed