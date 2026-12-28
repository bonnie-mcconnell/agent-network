from agents import brain, cleaner

CANDIDATES = [{"name": "bad", "score": 30}, {"name": "good", "score": 55}]


def test_model_cannot_hire_a_lower_ranked_agent(monkeypatch):
    monkeypatch.setattr(brain, "ask", lambda prompt: {"choice": "agent1"})
    assert cleaner.choose_partner(CANDIDATES) == "good"


def test_nonsense_from_model_falls_back(monkeypatch):
    monkeypatch.setattr(brain, "ask", lambda prompt: {"choice": "everyone"})
    assert cleaner.choose_partner(CANDIDATES) == "good"


def test_without_a_key_no_call_is_made():
    assert brain.ask("hello") is None
