import json

from network.identity import new_keypair, sign
from network.registry import AgentProfile


def encode(data) -> bytes:
    return json.dumps(data, sort_keys=True).encode()


class Agent:
    def __init__(self, name, owner, skill, work, choose=None, also_can=()):
        self._private, public = new_keypair()
        self.profile = AgentProfile(name, owner, frozenset([skill, *also_can]),
                                    frozenset([skill]), public)
        self._work = work
        self.choose = choose  # only lead agents need this

    def sign_review(self, subject, task_id):
        return sign(self._private, f"good:{subject}:{task_id}".encode())

    def handle(self, task):
        try:
            result = self._work(task["input"])
        except Exception:  # a crash is signed, so it counts as failed work
            result = "FAILED"
        reply = {"task_id": task["id"], "agent": self.profile.name,
                 "result": result}
        message = encode(reply)
        return message, sign(self._private, message)
