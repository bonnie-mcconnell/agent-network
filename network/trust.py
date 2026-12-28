class Reputation:
    START = 50

    def __init__(self):
        self._scores: dict[str, int] = {}

    def score(self, name: str) -> int:
        return self._scores.get(name, self.START)

    def record_result(self, name: str, passed: bool) -> None:
        change = 5 if passed else -20
        self._scores[name] = max(0, min(100, self.score(name) + change))