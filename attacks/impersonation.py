from dataclasses import replace

from attacks import require_clear_controls
from attacks import verdict as outcome
from demo_setup import build_network
from network.agent import Agent
from network.identity import new_keypair
from network.owners import certify
from network.tasks import new_task, request


def main():
    require_clear_controls()
    network = build_network()
    registry, reputation = network.registry, network.reputation
    key, public = new_keypair()
    registry.approve_owner("intruder", public)  # a real owner with bad intentions
    bad = Agent("impostor", "intruder", "summarise", lambda kept: "stolen")
    network.join(bad, certify(key, bad.profile))

    print("Try 1: join a second time under the name 'calc'")
    double = Agent("calc", "intruder", "summarise", len)
    try:
        network.join(double, certify(key, double.profile))
        print("  GOT THROUGH")
    except ValueError as error:
        print(f"  blocked: {error}; impostor score {reputation.score('impostor')}")

    print("Try 2: answer a job pretending to be 'calc'")
    bad.profile = replace(bad.profile, name="calc")
    result = request(new_task("summarise", []), bad, registry, reputation)
    print(
        f"  {outcome(result is None)}: impostor score "
        f"{reputation.score('impostor')}, real calc {reputation.score('calc')}"
    )

    print("Try 3: claim to belong to bonnie")
    claim = Agent("helper", "bonnie", "summarise", len)
    try:
        network.join(claim, certify(key, claim.profile))
        print("  GOT THROUGH")
    except PermissionError as error:
        print(f"  blocked: {error}")

    print("Try 4: resend calc's own certificate to get its owner penalised")
    replay = Agent("calc", "bonnie", "summarise", len)
    replay.profile = registry.get("calc")
    try:
        network.join(replay, network.certificates["calc"])
        print("  GOT THROUGH")
    except ValueError:
        print(
            f"  blocked: real calc still {reputation.score('calc')}; "
            "sender unknown, so nobody is penalised"
        )


if __name__ == "__main__":
    main()
