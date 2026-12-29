import json
import subprocess
import sys

import pytest


@pytest.mark.parametrize("args", [["--help"], ["jobs", "--help"], ["mcp", "--help"]])
def test_help_lazy_imports(args):
    code = f"""
import sys
from metamuse.cli import main
assert main({args!r}) == 0
heavy = {{"pydantic", "metamuse.app", "metamuse.models", "metamuse.jobs"}}
assert not heavy.intersection(sys.modules), heavy.intersection(sys.modules)
"""
    result = subprocess.run(
        [sys.executable, "-c", code], capture_output=True, text=True, timeout=15
    )
    assert result.returncode == 0, result.stderr
    assert "usage:" in result.stdout


def test_json_help_keeps_envelope_contract():
    result = subprocess.run(
        [sys.executable, "-m", "metamuse.cli", "--json", "--help"],
        capture_output=True,
        text=True,
        timeout=15,
    )
    assert result.returncode == 0, result.stderr
    envelope = json.loads(result.stdout)
    assert envelope["status"] == "ok"
    assert envelope["data"] == {"help": True}
    assert "usage:" in result.stderr
