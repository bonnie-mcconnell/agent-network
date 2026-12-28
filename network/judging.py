"""Who judges the work, and how the judge is kept honest."""

import random
import time

from network import control
from network.audit import UNREADABLE, checker_is_reliable, fault_is_real, tamper
from network.control import is_suspended, log
from network.tasks import new_task, request


def usable(verdict, claim):
    """Both answers must be true or false, and only readable totals can pass."""
    if not isinstance(verdict, dict) or not all(
        isinstance(verdict.get(stage), bool) for stage in ("cleaning", "totals")
    ):
        return False
    if not verdict["totals"]:
        return True
    summary = claim["summary"]
    totals = summary.get("totals") if isinstance(summary, dict) else None
    return isinstance(totals, dict) and all(isinstance(v, int) for v in totals.values())


def fault_in(claim, real, trap_verdict, expected):
    """Why these answers cost the checker points, or None if they can stand."""
    for stage, right in expected.items():
        if not right and not (isinstance(trap_verdict, dict) and trap_verdict.get(stage) is False):
            return "hidden trap"
    accuses_totals = (
        isinstance(real, dict) and real.get("cleaning") is True and real.get("totals") is False
    )
    if accuses_totals and not fault_is_real(claim, real.get("fault")):
        return "false accusation"
    if not usable(real, claim):
        return "unusable verdict"
    return None


class Judging:
    """Part of Network: assigns a checker, traps it and calls a jury."""

    def passes_audit(self, name, size, why):
        """Audit one checker. Failing costs points; passing earns nothing."""
        passed = checker_is_reliable(self.agents[name], self.registry, size)
        if not passed and not is_suspended(name):
            self.score(name, False, why)
        return passed

    def reliable_checker(self, size, rejected):
        """The network picks the judge, so the lead cannot choose its own.

        Every candidate is audited, then one of the best is drawn at random.
        """
        time.sleep(self.delay)
        control.ensure_running()
        passed = []
        for p in self.available("verify", rejected):
            if self.passes_audit(p.name, size, "audit"):
                passed.append(p.name)
            else:
                rejected.add(p.name)
        if not passed:
            raise LookupError("No usable agent can verify")
        best = max(map(self.reputation.score, passed))
        choice = random.choice([n for n in passed if self.reputation.score(n) == best])
        log("assigned", "network", f"{choice} to verify, from {passed}")
        return self.agents[choice]

    def overruled(self, lead, checker, claim, rejected):
        """Do two checkers with other owners both say the cleaning is right?

        Only checkers that pass an audit sit. With fewer than two there is no
        jury, and the assigned checker's verdict stands.
        """
        owners = {lead.profile.owner, checker.profile.owner}
        jury = []
        for p in self.available("verify", rejected):
            if len(jury) == 2:
                break
            if p.owner not in owners and self.passes_audit(
                p.name, len(claim["rows"]), "jury audit"
            ):
                jury.append(self.agents[p.name])
                owners.add(p.owner)
        if len(jury) < 2:
            return False
        for juror in jury:
            verdict = request(new_task("verify", claim), juror, self.registry)
            if not isinstance(verdict, dict) or verdict.get("cleaning") is not True:
                return False
        log(
            "overruled",
            checker.profile.name,
            f"{[j.profile.name for j in jury]} say the cleaning is right",
        )
        return True

    def judge(self, lead, checker, claim, rejected):
        """Return the first verdict that survives, with the checker who gave it.

        A "yes" is tested with a broken copy of the claim, sent in random order.
        A "no" about totals must name a real fault. A "no" about cleaning can
        be overruled by a jury.
        """
        while True:
            try:
                trap, expected = tamper(claim)
            except UNREADABLE:
                trap, expected = None, {}  # claim too broken to alter
            jobs = [("real", claim)] + ([("trap", trap)] if trap else [])
            random.shuffle(jobs)
            verdicts = {
                kind: request(new_task("verify", job), checker, self.registry) for kind, job in jobs
            }
            name = checker.profile.name
            if not is_suspended(name):  # a person stopping it is not its fault
                real = verdicts["real"]
                why = fault_in(claim, real, verdicts.get("trap"), expected)
                if not why and not real["cleaning"]:
                    if self.overruled(lead, checker, claim, rejected):
                        why = "overruled by jury"
                if not why:
                    return checker, real
                self.score(name, False, why)
            rejected.add(name)
            checker = self.reliable_checker(len(claim["rows"]), rejected)
