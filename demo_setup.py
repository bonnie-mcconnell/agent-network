"""The demo network: owners, three good agents and two bad ones."""
import csv

from agents.calculator import summarise
from agents.checker import verify
from agents.cleaner import choose_partner, clean
from network.agent import Agent
from network.identity import new_keypair
from network.owners import VerifiedRegistry, certify
from network.reviews import ReviewBoard
from network.team import Network
from network.trust import Reputation


def load_sales(path):
    with open(path, newline="", encoding="utf-8-sig") as file:
        return [{"line": number, **row}
                for number, row in enumerate(csv.DictReader(file), start=2)]


def lazy_summarise(kept):
    totals = {region: 0 for _, region, _ in kept}
    return {"totals": totals, "receipt": {region: [] for region in totals}}


def build_network():
    reputation = Reputation()
    registry = VerifiedRegistry(reputation)
    network = Network(registry, reputation, ReviewBoard(registry, reputation))
    owners = {}
    for owner in ("bonnie", "mallory"):
        owners[owner], public = new_keypair()
        registry.approve_owner(owner, public)
    for agent in (
        Agent("cleaner", "bonnie", "clean", clean, choose_partner),
        Agent("lazy-calc", "mallory", "summarise", lazy_summarise),
        Agent("calc", "bonnie", "summarise", summarise, also_can=("export",)),
        Agent("yes-checker", "mallory", "verify",
              lambda job: {"cleaning": True, "totals": True}),
        Agent("checker", "bonnie", "verify", verify),
    ):
        network.join(agent, certify(owners[agent.profile.owner], agent.profile))
    return network
