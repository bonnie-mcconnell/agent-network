"""Runs one agent: python -m network.worker NAME. Speaks one JSON line each way."""

import json
import sys

from demo_setup import AGENTS
from network.agent import Agent


def main(name):
    owner, skill, work, choose, also_can = AGENTS[name]
    agent = Agent(name, owner, skill, work, choose, also_can)  # the key is made here
    public = agent.profile.public.public_bytes_raw().hex()
    print(json.dumps({"public": public}), flush=True)
    for line in sys.stdin:
        request = json.loads(line)
        if "choose" in request:
            answer = {"choice": agent.choose(request["choose"])}
        else:
            message, signature = agent.handle(request["task"])
            answer = {"message": message.decode(), "signature": signature.hex()}
        print(json.dumps(answer), flush=True)


if __name__ == "__main__":
    main(sys.argv[1])
