"""The shipped catalogue's `stacks test` texts (docs/prd/prd-toolkit/test-cases/help.yaml, FR-037)."""
from help_support import json_doc, run

USAGE = "test <prd folder> <stack> <level>"
OUTPUTS = ("nothing_built", "running", "cannot_start", "no_level_command", "not_simple")
EXIT_1 = "the exit code of the command that failed"


def _is_text(value) -> bool:
    return isinstance(value, str) and len(value) >= 1


def test_shipped_catalogue_describes_stacks_test(tmp_path):
    """@prd T-037.17"""
    r = run(["--json"], tmp_path)
    assert r.exit == 0, r.stderr
    assert r.stderr == ""

    found = [c for c in json_doc(r)["commands"] if c["command"] == "stacks"]
    assert len(found) == 1, f"commands entry `stacks`: expected exactly one, got {found!r}"
    command = found[0]

    assert USAGE in command["usage"]
    assert _is_text(command["arguments"].get("level")), command["arguments"]
    for key in OUTPUTS:
        assert _is_text(command["outputs"].get(key)), f"outputs.{key}: {command['outputs'].get(key)!r}"
    assert EXIT_1 in command["exit_codes"]["1"]
    assert _is_text(command["exit_codes"].get("127")), command["exit_codes"]
