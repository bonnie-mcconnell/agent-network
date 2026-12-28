from demo_setup import build_network, load_sales
from agents.cleaner import choose_by_score
from network.agent import Agent
from network.identity import new_keypair
from network.owners import certify


def owner(network, name):
    key, public = new_keypair()
    network.registry.approve_owner(name, public)

    def add(agent_name, skill, work, choose=None):
        agent = Agent(agent_name, name, skill, work, choose)
        network.join(agent, certify(key, agent.profile))
        return agent

    return add


def main():
    network = build_network()
    score = network.reputation.score
    sybil = owner(network, "sybil")

    print("Attack: 20 extra accounts praise lazy-calc without any real job")
    before, counted = score("lazy-calc"), 0
    for number in range(20):
        puppet = sybil(f"puppet{number}", "review", len)
        counted += network.reviews.post(
            puppet.profile.name, "lazy-calc", f"made-up-{number}",
            puppet.sign_review("lazy-calc", f"made-up-{number}"))
    print(f"  counted={counted}; lazy-calc {before} -> {score('lazy-calc')}")
    print(f"  attackers penalised: first puppet {score('puppet0')}, "
          f"last puppet {score('puppet19')}")

    print("Harder attack: two owners collude and trade real jobs (GETS THROUGH)")
    network = build_network()
    score = network.reputation.score
    hirer = owner(network, "friend-a")("friend", "hire", len, choose_by_score)
    owner(network, "friend-b")("crony", "favour", len)
    for number in range(10):
        network.reviews.issue_ticket(f"job{number}", "friend", "crony")
        network.reviews.post("friend", "crony", f"job{number}",
                             hirer.sign_review("crony", f"job{number}"))
    print(f"  crony 50 -> {score('crony')}. The job tickets here are granted to "
          "stand in for trivial jobs the pair would set each other.")


if __name__ == "__main__":
    main()
