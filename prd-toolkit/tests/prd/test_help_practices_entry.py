"""The shipped catalogue's table.practices entry (test-cases/help.yaml; AC-037.14)."""
from help_support import json_doc, run

STACK_RULE = ("Stack is an optional sixth column, read only in a PRD with a stacks folder: "
              "one configured stack, or empty or `-` for every stack.")


def test_practices_entry_describes_the_stack_column(tmp_path):
    """@prd T-037.14"""
    r = run(["--json"], tmp_path)
    assert r.exit == 0, r.stderr
    assert r.stderr == ""
    entries = [e for e in json_doc(r)["entries"] if e["key"] == "table.practices"]
    assert len(entries) == 1, f"{len(entries)} entries with the key table.practices"
    assert [rule for rule in entries[0]["rules"] if rule.startswith("Stack is")] == [STACK_RULE]
