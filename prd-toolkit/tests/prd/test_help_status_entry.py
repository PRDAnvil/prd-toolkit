"""The shipped catalogue's entry of the status command (FR-037; test-cases/help.yaml)."""
from help_support import json_doc, run


def test_t037_7_status_entry_describes_stack(tmp_path):
    """@prd T-037.7"""
    r = run(["--json"], tmp_path)
    assert r.exit == 0, r.stderr
    assert r.stderr_bytes == b""
    entries = [entry for entry in json_doc(r)["commands"] if entry["command"] == "status"]
    assert len(entries) == 1, entries
    entry = entries[0]

    assert "[--stack <stack>]" in entry["usage"]

    arguments = entry["arguments"]
    assert "--stack <stack>" in arguments, arguments
    text = arguments["--stack <stack>"]
    assert isinstance(text, str) and len(text) >= 1, text

    outputs = entry["outputs"]
    for key in ("stacks_part", "stacks_line", "json_stacks", "unknown_stack"):
        assert key in outputs, (key, outputs)
        assert isinstance(outputs[key], str) and len(outputs[key]) >= 1, (key, outputs[key])
