"""A review counts only if it is backed by a real, passed job.

The network issues one ticket per passed job. The review must be signed by the
agent that did the hiring, and an owner cannot praise their own agents.
"""

from network.control import log
from network.identity import is_genuine


class ReviewBoard:
    def __init__(self, registry, reputation):
        self._registry = registry
        self._reputation = reputation
        self._tickets = {}

    def issue_ticket(self, task_id, hirer, worker):
        self._tickets[task_id] = (hirer, worker)

    def post(self, reviewer, subject, task_id, signature):
        message = f"good:{subject}:{task_id}".encode()
        profile = self._registry.get(reviewer)
        if not is_genuine(profile.public, signature, message):
            return self._refuse(reviewer, "bad signature")
        if self._tickets.get(task_id) != (reviewer, subject):
            return self._punish(reviewer, "no passed job backs this review")
        if profile.owner == self._registry.get(subject).owner:
            return self._punish(reviewer, "same owner as the agent reviewed")
        del self._tickets[task_id]  # one review per job
        self._reputation.record_review(subject)
        log("review", reviewer, f"earned review of {subject} counted")
        return True

    def _punish(self, reviewer, reason):
        """The signature is genuine, so we know who tried to cheat."""
        self._reputation.record_abuse(reviewer)
        return self._refuse(reviewer, reason)

    def _refuse(self, reviewer, reason):
        log("rejected", reviewer, f"review refused: {reason}")
        return False
