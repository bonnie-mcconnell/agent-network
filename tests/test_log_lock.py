"""Two processes logging at once must not look like tampering."""

import subprocess
import sys

from network import control

WRITER = """
import sys
from pathlib import Path
from network import control
control.LOG_FILE = Path(sys.argv[1])
for _ in range(150):
    control.log("x", "a", "b")
"""


def test_two_writers_keep_the_chain_intact():
    command = [sys.executable, "-c", WRITER, str(control.LOG_FILE)]
    writers = [subprocess.Popen(command) for _ in range(2)]
    assert [w.wait(timeout=60) for w in writers] == [0, 0]
    assert len(control.read_log()) == 300
    assert control.log_is_intact()
