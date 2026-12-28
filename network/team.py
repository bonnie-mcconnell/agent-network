from uuid import uuid4
from network.tasks import request, run_task


def new_task(data):
    return {"id": str(uuid4()), "input": data}


def run_team(rows, planner, agents, registry, reputation):
    """The planner plans, then partners are chosen by skill and reputation."""
    steps = request(new_task(rows), planner, registry)
    if steps != ["summarise", "verify"]:
        raise ValueError("No usable plan")

    worker = agents[registry.best_for(steps[0], reputation).name]
    checker = agents[registry.best_for(steps[1], reputation).name]
    accepted = {}

    def check(data, totals):
        job = new_task({"rows": data, "totals": totals})
        verdict = request(job, checker, registry)
        if verdict is True:
            accepted.update(totals)
        return verdict is True

    passed = run_task(new_task(rows), worker, registry, reputation, check)
    return worker.profile.name, passed, accepted