"""Keep every test's log and settings away from your real ones."""

import pytest

from network import control


@pytest.fixture(autouse=True)
def private_files(tmp_path, monkeypatch):
    monkeypatch.delenv("AI_API_KEY", raising=False)  # tests never go online
    monkeypatch.setattr(control, "STOP_FILE", tmp_path / "STOP")
    monkeypatch.setattr(control, "LOG_FILE", tmp_path / "activity.log")
    monkeypatch.setattr(control, "STATE_FILE", tmp_path / "state.json")
    monkeypatch.setattr(control, "SETTINGS_FILE", tmp_path / "settings.json")
