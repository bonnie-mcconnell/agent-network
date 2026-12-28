from dataclasses import replace

from demo_setup import build_network
from network.agent import Agent
from network.identity import new_keypair
from network.owners import certify
from network.tasks import new_task, request


def main():
    network = build_network()
    registry, reputation = network.registry, network.reputation
    key, public = new_keypair()
    registry.approve_owner("intruder", public)  # a real owner with bad intentions
    bad = Agent("impostor", "intruder", "summarise", lambda kept: "stolen")
    network.join(bad, certify(key, bad.profile))

    print("Try 1: join a second time under the name 'calc'")
    copy = Agent("calc", "intruder", "summarise", len)
    try:
        network.join(copy, certify(key, copy.profile))
        print("  GOT THROUGH")
    except ValueError as error:
        print(f"  blocked: {error}; impostor score {reputation.score('impostor')}")

    print("Try 2: answer a job pretending to be 'calc'")
    bad.profile = replace(bad.profile, name="calc")
    result = request(new_task("summarise", []), bad, registry, reputation)
    print(f"  accepted={result is not None}; impostor score "
          f"{reputation.score('impostor')}, real calc {reputation.score('calc')}")

    print("Try 3: claim to belong to bonnie")
    claim = Agent("helper", "bonnie", "summarise", len)
    try:
        network.join(claim, certify(key, claim.profile))
        print("  GOT THROUGH")
    except PermissionError as error:
        print(f"  blocked: {error}")


if __name__ == "__main__":
    main()
