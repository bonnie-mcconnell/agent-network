"""Lead agent: cleans messy sales rows and chooses its own partners."""

from decimal import Decimal

from agents import brain
from network.control import log

REGIONS = ("Waikato", "Otago", "Auckland")
MAX_CENTS = 10**12


def parse_amount(text):
    try:
        cents = Decimal(text.strip().replace("$", "").replace(",", "")) * 100
    except ArithmeticError:
        return None
    if not cents.is_finite() or not 0 < cents <= MAX_CENTS or cents != int(cents):
        return None
    return int(cents)


def clean(job):
    """Every input line ends up either kept or rejected with a reason."""
    names = {region.lower(): region for region in REGIONS}
    names.update(job["aliases"])
    kept, rejected, seen = [], [], set()
    for row in job["rows"]:
        # A short CSV line leaves fields as None
        order_id = (row["order_id"] or "").strip()
        region = names.get((row["region"] or "").strip().lower())
        cents = parse_amount(row["amount"] or "")
        if not order_id:
            rejected.append([row["line"], "missing order id"])
        elif order_id in seen:
            rejected.append([row["line"], "duplicate order"])
        elif region is None:
            rejected.append([row["line"], "unknown region"])
        elif cents is None:
            rejected.append([row["line"], "bad amount"])
        else:
            kept.append([row["line"], region, cents])
            seen.add(order_id)
    return {"kept": kept, "rejected": rejected}


def choose_by_score(candidates):
    return max(candidates, key=lambda c: c["score"])["name"]


def choose_partner(candidates):
    """Let the model decide, within limits. Falls back to the best score."""
    best = max(c["score"] for c in candidates)
    # Names are hidden so the model judges the record, not the label
    options = {f"agent{i}": c for i, c in enumerate(candidates, 1)}
    answer = brain.ask(
        "You are hiring one agent for a task. Scores are earned from checked "
        f"work: { ({key: c['score'] for key, c in options.items()}) }. "
        'Reply as JSON: {"choice": "agentN", "reason": "one short sentence"}.'
    )
    if isinstance(answer, dict):
        picked = options.get(str(answer.get("choice")))
        if picked and picked["score"] == best:
            log(
                "ai",
                brain.model_name(),
                f"picked {picked['name']}: {str(answer.get('reason'))[:120]}",
            )
            return picked["name"]
        log("fallback", "model", "choice was not one of the best agents")
    return choose_by_score(candidates)
