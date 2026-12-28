"""Only owners a person has approved can add agents, by signing each profile."""
import json

from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat

from network.identity import is_genuine, sign
from network.registry import Registry


def profile_bytes(profile):
    """Everything the owner vouches for, including key and permissions."""
    key = profile.public.public_bytes(Encoding.Raw, PublicFormat.Raw).hex()
    return json.dumps([profile.name, profile.owner, sorted(profile.skills),
                       sorted(profile.permissions), key]).encode()


def certify(owner_private_key, profile):
    return sign(owner_private_key, profile_bytes(profile))


class VerifiedRegistry(Registry):
    def __init__(self, reputation):
        super().__init__()
        self._owners = {}
        self._reputation = reputation

    def approve_owner(self, name, public_key):
        """Done by the person running the network, never by an agent."""
        if name in self._owners:
            raise ValueError(f"Owner already approved: {name}")
        self._owners[name] = public_key

    def register(self, profile, certificate=b""):
        key = self._owners.get(profile.owner)
        if key is None or not is_genuine(key, certificate, profile_bytes(profile)):
            raise PermissionError(f"Owner did not approve: {profile.name}")
        siblings = [a.name for a in self._agents.values() if a.owner == profile.owner]
        super().register(profile)
        # A new name must not wash away an owner's bad record
        worst = min(map(self._reputation.score, siblings), default=None)
        if worst is not None and worst < self._reputation.START:
            self._reputation.start_at(profile.name, worst)
