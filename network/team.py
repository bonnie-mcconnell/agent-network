"""One job: the lead cleans, hires a totaller and a checker, and is checked too."""
import json
import random
import time

from network import control
from network.audit import checker_is_reliable, tamper
from network.control import is_suspended, log
from network.tasks import new_task, request


class Network:
    def __init__(self, registry, reputation, reviews):
        self.registry, self.reputation, self.reviews = registry, reputation, reviews
        self.agents = {}
        self.delay = 0  # seconds between hires, so a person can follow along

    def join(self, agent, certificate):
        try:
            self.registry.register(agent.profile, certificate)
        except ValueError:  # owner proven, but the name belongs to someone else
            for name, other in self.agents.items():
                if other.profile.owner == agent.profile.owner:
                    self.reputation.record_abuse(name)
                    log("penalty", name, f"owner tried to take '{agent.profile.name}'")
            self.save()
            raise
        self.agents[agent.profile.name] = agent
        self.save()

    def save(self):
        """Snapshot of profiles and scores for the person watching."""
        control.STATE_FILE.write_text(json.dumps([
            {"name": name, "owner": a.profile.owner,
             "can": sorted(a.profile.skills),
             "allowed": sorted(a.profile.permissions),
             "score": self.reputation.score(name)}
            for name, a in self.agents.items()]), encoding="utf-8")

    def hire(self, lead, skill, excluded=()):
        """The lead agent chooses from the directory; no person picks."""
        time.sleep(self.delay)
        control.ensure_running()
        candidates = [{"name": p.name, "score": self.reputation.score(p.name)}
                      for p in self.registry.find_by_skill(skill)
                      if skill in p.permissions and p.name not in excluded
                      and not is_suspended(p.name)]
        if not candidates:
            raise LookupError(f"No usable agent can {skill}")
        choice = lead.choose(candidates)
        if choice not in [c["name"] for c in candidates]:
            raise LookupError(f"{lead.profile.name} chose an agent not offered")
        log("hired", lead.profile.name,
            f"chose {choice} to {skill} from {[(c['name'], c['score']) for c in candidates]}")
        return self.agents[choice]

    def score(self, name, passed, why):
        self.reputation.record_result(name, passed)
        self.save()
        log("scored", name, f"{why} {'passed' if passed else 'failed'}, "
                            f"score now {self.reputation.score(name)}")

    def reliable_checker(self, lead, size, rejected):
        while True:
            checker = self.hire(lead, "verify", rejected)
            name = checker.profile.name
            ok = checker_is_reliable(checker, self.registry, size)
            self.score(name, ok, "audit")
            if ok:
                return checker
            rejected.add(name)

    def judge(self, lead, checker, claim, rejected):
        """Ask for a verdict, hiding an altered copy of the same claim beside it.

        The copy is wrong by construction, so a checker that approves it is
        caught without the network needing to know the right answer.
        """
        while True:
            try:
                trap, expected = tamper(claim)
            except (KeyError, IndexError, TypeError):
                trap, expected = None, {}  # claim too broken to alter
            jobs = [("real", claim)] + ([("trap", trap)] if trap else [])
            random.shuffle(jobs)
            verdicts = {kind: request(new_task("verify", job), checker, self.registry)
                        for kind, job in jobs}
            name = checker.profile.name
            caught = trap and not all(
                isinstance(verdicts["trap"], dict) and verdicts["trap"].get(stage) is False
                for stage, right in expected.items() if not right)
            if not caught:
                return checker, verdicts["real"]
            self.score(name, False, "hidden trap")
            rejected.add(name)
            checker = self.reliable_checker(lead, len(claim["rows"]), rejected)

    def run_job(self, lead, rows, aliases):
        """Returns the checked result, or None if the cleaning was wrong."""
        job = {"rows": rows, "aliases": aliases}
        cleaned = request(new_task("clean", job), lead, self.registry)
        if not isinstance(cleaned, dict) or "kept" not in cleaned:
            self.score(lead.profile.name, False, "cleaning")
            return None
        rejected_checkers, failed = set(), set()
        checker = self.reliable_checker(lead, len(rows), rejected_checkers)
        while True:
            worker = self.hire(lead, "summarise", failed)
            name = worker.profile.name
            work = new_task("summarise", cleaned["kept"])
            summary = request(work, worker, self.registry)
            claim = {**job, "cleaned": cleaned, "summary": summary}
            checker, verdict = self.judge(lead, checker, claim, rejected_checkers)
            if not isinstance(verdict, dict):
                return None
            if not verdict["cleaning"]:
                self.score(lead.profile.name, False, "cleaning")
                return None
            self.score(name, verdict["totals"], "totals")
            if verdict["totals"]:
                self.score(lead.profile.name, True, "cleaning")
                self.reviews.issue_ticket(work["id"], lead.profile.name, name)
                return {"worker": name, "checker": checker.profile.name,
                        "totals": summary["totals"], "rejected": cleaned["rejected"],
                        "task_id": work["id"]}
            failed.add(name)
