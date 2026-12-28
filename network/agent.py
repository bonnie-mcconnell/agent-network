import json
from network.identity import new_keypair, sign
from network.registry import AgentProfile

def encode(data) -> bytes:
    return json.dumps(data, sort_keys=True).encode()

class Agent:
    def __init__(self, name, owner, skill, work):
        self._private, public = new_keypair()
        self.profile = AgentProfile(name, owner, frozenset([skill]),
                                    frozenset([skill]), public)
        self._work = work

    def handle(self, task):
        reply = {"task_id": task["id"], "agent": self.profile.name,
                 "result": self._work(task["input"])}
        message = encode(reply)
        return message, sign(self._private, message)

    