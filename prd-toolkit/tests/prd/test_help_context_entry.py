"""The shipped catalogue's `context` entry describes --stack (FR-037)."""
from help_support import json_doc, run


def test_context_entry_describes_stack(tmp_path):
    """@prd T-037.9"""
    r = run(["--json"], tmp_path)
    assert r.exit == 0, r.stderr
    assert r.stderr_bytes == b""
    entries = [e for e in json_doc(r)["commands"] if e["command"] == "context"]
    assert len(entries) == 1, entries
    entry = entries[0]
    assert "[--stack STACK]" in entry["usage"], entry["usage"]
    text = entry["arguments"].get("--stack")
    assert isinstance(text, str) and text, entry["arguments"]
    for name in (
        "header_stack_line",
        "stack_profile_item",
        "stack_status_line",
        "json_stack",
        "stack_needs_area",
        "unknown_stack",
        "stack_not_for_area",
    ):
        text = entry["outputs"].get(name)
        assert isinstance(text, str) and text, f"outputs.{name} is {text!r}"
