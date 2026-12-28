"""An agent in its own process. The network only ever sees its public key."""

import json
import os
import subprocess
import sys

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

from network.registry import AgentProfile


class ProcessAgent:
    def __init__(self, name, owner, skill, also_can=()):
        env = dict(os.environ)
        if skill != "clean":  # only the lead agent needs the model key
            env.pop("AI_API_KEY", None)
        self.process = subprocess.Popen(
            [sys.executable, "-m", "network.worker", name],
            env=env,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            text=True,
            encoding="utf-8",
        )
        self.pid = self.process.pid
        public = Ed25519PublicKey.from_public_bytes(bytes.fromhex(self._read()["public"]))
        self.profile = AgentProfile(
            name, owner, frozenset([skill, *also_can]), frozenset([skill]), public
        )

    def _read(self):
        return json.loads(self.process.stdout.readline())

    def _ask(self, request):
        self.process.stdin.write(json.dumps(request) + "\n")
        self.process.stdin.flush()
        return self._read()

    def handle(self, task):
        try:
            answer = self._ask({"task": task})
            return answer["message"].encode(), bytes.fromhex(answer["signature"])
        except (OSError, ValueError, KeyError):  # dead or talking nonsense
            return None

    def choose(self, candidates):
        return self._ask({"choose": candidates})["choice"]

    def stop(self):
        self.process.kill()

    def close(self):
        self.stop()
        self.process.wait()
        self.process.stdin.close()
        self.process.stdout.close()
