class Reputation:
    START = 50
    PASS_REWARD = 5
    FAIL_PENALTY = 20
    REVIEW_REWARD = 2
    ABUSE_PENALTY = 10

    def __init__(self):
        self._scores: dict[str, int] = {}

    def score(self, name: str) -> int:
        return self._scores.get(name, self.START)

    def record_result(self, name: str, passed: bool) -> None:
        self._change(name, self.PASS_REWARD if passed else -self.FAIL_PENALTY)

    def record_review(self, name: str) -> None:
        self._change(name, self.REVIEW_REWARD)

    def record_abuse(self, name: str) -> None:
        self._change(name, -self.ABUSE_PENALTY)

    def start_at(self, name: str, score: int) -> None:
        self._scores[name] = score

    def _change(self, name: str, amount: int) -> None:
        self._scores[name] = max(0, min(100, self.score(name) + amount))
