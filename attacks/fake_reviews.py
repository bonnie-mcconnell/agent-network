from agents.calculator import summarise
from agents.cleaner import clean
from attacks import require_clear_controls
from attacks import verdict as outcome
from demo_setup import build_network, load_sales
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
    require_clear_controls()
    network = build_network()
    score = network.reputation.score
    sybil = owner(network, "sybil")

    print("Attack: 20 extra accounts praise lazy-calc without any real job")
    before, counted = score("lazy-calc"), 0
    for number in range(20):
        puppet = sybil(f"puppet{number}", "review", len)
        counted += network.reviews.post(
            puppet.profile.name,
            "lazy-calc",
            f"made-up-{number}",
            puppet.sign_review("lazy-calc", f"made-up-{number}"),
        )
    print(
        f"  {outcome(counted == 0)}: counted={counted}; lazy-calc {before} -> {score('lazy-calc')}"
    )
    print(
        f"  attackers penalised: first puppet {score('puppet0')}, last puppet {score('puppet19')}"
    )

    print("Harder attack: two owners collude, hiring each other for real jobs")
    network = build_network()
    score = network.reputation.score
    hirer = owner(network, "friend-a")("friend", "clean", clean, lambda candidates: "crony")
    owner(network, "friend-b")("crony", "summarise", summarise)
    rows, reviews = load_sales("data/sales.csv"), 0
    for _ in range(5):
        job = network.run_job(hirer, rows, {})
        reviews += network.reviews.post(
            "friend", "crony", job["task_id"], hirer.sign_review("crony", job["task_id"])
        )
    print(f"  {outcome(reviews == 0)}: {reviews} reviews counted, crony 50 -> {score('crony')}")


if __name__ == "__main__":
    main()
