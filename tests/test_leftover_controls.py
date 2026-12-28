"""Settings a person left behind, and a damaged log, must not cause crashes."""

import pytest

from attacks import require_clear_controls
from network import control


def test_damaged_log_is_reported_not_crashed_on():
    control.LOG_FILE.write_text('garbage\n5\n{"hash": "x"}\n')
    assert not control.log_is_intact()
    control.log("note", "human", "logging still works")
    assert control.read_log()[-1]["event"] == "note"


def test_suspended_agent_gets_an_instruction():
    control.save_settings({"suspended": ["calc"], "aliases": {}})
    with pytest.raises(SystemExit, match="resume calc"):
        require_clear_controls()


def test_stopped_network_gets_an_instruction():
    control.STOP_FILE.touch()
    with pytest.raises(SystemExit, match="console start"):
        require_clear_controls()
