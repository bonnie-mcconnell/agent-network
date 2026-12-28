"""The demo network: owners, three good agents and two bad ones."""

import csv
import weakref

from agents.calculator import summarise
from agents.checker import verify
from agents.cleaner import choose_partner, clean
from network.agent import Agent
from network.identity import new_keypair
from network.owners import VerifiedRegistry, certify
from network.process_agent import ProcessAgent
from network.reviews import ReviewBoard
from network.team import Network
from network.trust import Reputation


def load_sales(path):
    with open(path, newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)
        missing = {"order_id", "region", "amount"} - set(reader.fieldnames or [])
        if missing:
            raise ValueError(f"{path} has no column: {', '.join(sorted(missing))}")
        return [{"line": number, **row} for number, row in enumerate(reader, start=2)]


def lazy_summarise(kept):
    totals = {region: 0 for _, region, _ in kept}
    return {"totals": totals, "receipt": {region: [] for region in totals}}


def yes_verify(job):
    return {"cleaning": True, "totals": True}


# name: (owner, skill, work, how a lead chooses, extra skills)
AGENTS = {
    "cleaner": ("bonnie", "clean", clean, choose_partner, ()),
    "lazy-calc": ("mallory", "summarise", lazy_summarise, None, ()),
    "calc": ("bonnie", "summarise", summarise, None, ("export",)),
    "yes-checker": ("mallory", "verify", yes_verify, None, ()),
    "checker": ("bonnie", "verify", verify, None, ()),
}


# Demo only, so attacks can add agents. The network never holds a private key.
_owner_keys = weakref.WeakKeyDictionary()


def add_checker(network, name, owner, work=verify):
    """Approve a new owner if needed, then join one more checker."""
    keys = _owner_keys[network]
    if owner not in keys:
        keys[owner], public = new_keypair()
        network.registry.approve_owner(owner, public)
    agent = Agent(name, owner, "verify", work)
    network.join(agent, certify(keys[owner], agent.profile))


def build_network(processes=False):
    reputation = Reputation()
    registry = VerifiedRegistry(reputation)
    network = Network(registry, reputation, ReviewBoard(registry, reputation))
    owners = {}
    for owner in ("bonnie", "mallory"):
        owners[owner], public = new_keypair()
        registry.approve_owner(owner, public)
    _owner_keys[network] = owners
    for name, (owner, skill, work, choose, also_can) in AGENTS.items():
        agent = (
            ProcessAgent(name, owner, skill, also_can)
            if processes
            else Agent(name, owner, skill, work, choose, also_can)
        )
        network.join(agent, certify(owners[owner], agent.profile))
    return network
