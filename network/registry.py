from dataclasses import dataclass
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey


@dataclass(frozen=True)
class AgentProfile:
    name: str
    owner: str
    skills: frozenset[str]
    permissions: frozenset[str]
    public: Ed25519PublicKey

class Registry:
    def __init__(self):
        self._agents: dict[str, AgentProfile] = {}

    def register(self, profile):
        if profile.name in self._agents:
            raise ValueError(f"Name already taken: {profile.name}")
        else:
            self._agents[profile.name] = profile

    def get(self, name):
        return self._agents[name] # raises KeyError if unknown

    def find_by_skill(self, skill: str) -> list[AgentProfile]:
        return [agent for agent in self._agents.values() if skill in agent.skills]

    def best_for(self, skill: str, reputation):
        agents = self.find_by_skill(skill)
        if not agents:
            raise LookupError(f"No agent has skill: {skill}")
        return max(agents, key=lambda a: reputation.score(a.name))

