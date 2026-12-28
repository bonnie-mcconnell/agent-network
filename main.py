import csv
from decimal import Decimal

from agents.calculator import summarise
from agents.checker import verify
from agents.planner import plan
from network.agent import Agent
from network.registry import Registry
from network.team import run_team
from network.trust import Reputation


def load_sales(path):
    with open(path, newline="") as file:
        return [[row["region"], int(Decimal(row["amount"]) * 100)]
                for row in csv.DictReader(file)]


def lazy_summarise(rows):
    return {region: 0 for region, _ in rows}


def main():
    rows = load_sales("data/sales.csv")
    registry, reputation = Registry(), Reputation()
    planner = Agent("planner", "bonnie", "plan", plan)
    team = [
        planner,
        Agent("lazy-calc", "mallory", "summarise", lazy_summarise),
        Agent("calc", "bonnie", "summarise", summarise),
        Agent("checker", "bonnie", "verify", verify),
    ]
    agents = {agent.profile.name: agent for agent in team}
    for agent in team:
        registry.register(agent.profile)

    for attempt in (1, 2):
        name, passed, totals = run_team(rows, planner, agents, registry, reputation)
        print(f"Round {attempt}: {name} passed={passed} "
              f"score={reputation.score(name)} totals={totals}")


if __name__ == "__main__":
    main()