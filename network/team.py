"""One job: the lead cleans, hires a totaller, and every stage is checked."""

import json
import time

from network import control
from network.control import is_suspended, log
from network.judging import Judging
from network.tasks import new_task, request, run_aside


class Network(Judging):
    """The directory and the job. Judging the checker lives in judging.py."""

    def __init__(self, registry, reputation, reviews):
        self.registry, self.reputation, self.reviews = registry, reputation, reviews
        self.agents = {}
        self.certificates = {}  # public: anyone may read and resend these
        self.delay = 0  # seconds between hires, so a person can follow along

    def join(self, agent, certificate):
        try:
            self.registry.register(agent.profile, certificate)
        except ValueError:  # the name is already taken
            known = self.agents.get(agent.profile.name)
            if known and known.profile == agent.profile:
                log(
                    "rejected",
                    "unknown",
                    f"replayed certificate of '{agent.profile.name}'",
                )
                raise  # it proves nothing about who sent it, so blame nobody
            for name, other in self.agents.items():
                if other.profile.owner == agent.profile.owner:
                    self.reputation.record_abuse(name)
                    log("penalty", name, f"owner tried to take '{agent.profile.name}'")
            self.save()
            raise
        self.agents[agent.profile.name] = agent
        self.certificates[agent.profile.name] = certificate
        self.save()

    def close(self):
        """End any agents that run as separate processes."""
        for agent in self.agents.values():
            if hasattr(agent, "close"):
                agent.close()

    def save(self):
        """Snapshot of profiles and scores for the person watching."""
        control.STATE_FILE.write_text(
            json.dumps(
                [
                    {
                        "name": name,
                        "owner": a.profile.owner,
                        "can": sorted(a.profile.skills),
                        "allowed": sorted(a.profile.permissions),
                        "score": self.reputation.score(name),
                    }
                    for name, a in self.agents.items()
                ]
            ),
            encoding="utf-8",
        )

    def available(self, skill, excluded=()):
        """Profiles that may be given this kind of work right now."""
        return [
            p
            for p in self.registry.find_by_skill(skill)
            if skill in p.permissions and p.name not in excluded and not is_suspended(p.name)
        ]

    def hire(self, lead, skill, excluded=()):
        """The lead agent chooses from the directory; no person picks."""
        time.sleep(self.delay)
        control.ensure_running()
        candidates = [
            {"name": p.name, "score": self.reputation.score(p.name)}
            for p in self.available(skill, excluded)
        ]
        if not candidates:
            raise LookupError(f"No usable agent can {skill}")
        offered = [dict(c) for c in candidates]  # the lead gets its own copy
        choice = run_aside(lambda: lead.choose(offered), lead)
        if choice not in [c["name"] for c in candidates]:
            raise LookupError(f"{lead.profile.name} chose an agent not offered")
        log(
            "hired",
            lead.profile.name,
            f"chose {choice} to {skill} from {[(c['name'], c['score']) for c in candidates]}",
        )
        return self.agents[choice]

    def score(self, name, passed, why):
        self.reputation.record_result(name, passed)
        self.save()
        log(
            "scored",
            name,
            f"{why} {'passed' if passed else 'failed'}, score now {self.reputation.score(name)}",
        )

    def run_job(self, lead, rows, aliases):
        """Returns the checked result, or None if the cleaning was wrong."""
        if not rows:
            log("empty", "network", "the file has no rows, so nobody is hired or scored")
            return None
        job = {"rows": rows, "aliases": aliases}
        cleaned = request(new_task("clean", job), lead, self.registry)
        if is_suspended(lead.profile.name):
            return None  # stopped by a person, so no score either way
        if not isinstance(cleaned, dict) or "kept" not in cleaned:
            self.score(lead.profile.name, False, "cleaning")
            return None
        rejected_checkers, failed = set(), set()
        checker = self.reliable_checker(len(rows), rejected_checkers)
        while True:
            worker = self.hire(lead, "summarise", failed)
            name = worker.profile.name
            work = new_task("summarise", cleaned["kept"])
            summary = request(work, worker, self.registry)
            if is_suspended(name):
                failed.add(name)  # hire someone else, no penalty
                continue
            claim = {**job, "cleaned": cleaned, "summary": summary}
            checker, verdict = self.judge(lead, checker, claim, rejected_checkers)
            if not verdict["cleaning"]:
                self.score(lead.profile.name, False, "cleaning")
                return None
            # Totalling nothing is no evidence of good work, so it earns nothing
            if cleaned["kept"] or not verdict["totals"]:
                self.score(name, verdict["totals"], "totals")
            if verdict["totals"]:
                self.score(lead.profile.name, True, "cleaning")
                self.score(checker.profile.name, True, "checking")
                self.reviews.issue_ticket(work["id"], lead.profile.name, name)
                return {
                    "worker": name,
                    "checker": checker.profile.name,
                    "totals": summary["totals"],
                    "rejected": cleaned["rejected"],
                    "task_id": work["id"],
                }
            failed.add(name)
