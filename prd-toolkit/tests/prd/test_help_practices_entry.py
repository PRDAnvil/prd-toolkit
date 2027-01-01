"""The shipped catalogue's table.practices entry (test-cases/help.yaml; AC-037.14 and AC-037.19)."""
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


HEADING_RULE = ("Lint checks no heading but the sixth: in a PRD with a stacks folder, one that reads `stack` in "
                "another case, or in backticks, is a finding.")
OLD_HEADING_RULE = "does not check the header row"
HEADING_MESSAGE = ("the sixth heading of the Practices table is '<cell>'; write Stack, or no practice names a stack")


def test_practices_entry_describes_the_check_on_the_sixth_heading(tmp_path):
    """@prd T-037.19"""
    r = run(["--json"], tmp_path)
    assert r.exit == 0, r.stderr
    assert r.stderr == ""
    doc = json_doc(r)

    entries = [e for e in doc["entries"] if e["key"] == "table.practices"]
    assert len(entries) == 1, f"{len(entries)} entries with the key table.practices"
    rules = entries[0]["rules"]
    holding = [rule for rule in rules if HEADING_RULE in rule]
    assert len(holding) == 1, f"{len(holding)} rules hold {HEADING_RULE!r}: {rules!r}"
    assert [rule for rule in rules if OLD_HEADING_RULE in rule] == []

    notes = [n for n in doc["rules"]["practices"]["notes"] if n["message"] == HEADING_MESSAGE]
    assert len(notes) == 1, f"{len(notes)} practices notes with the message {HEADING_MESSAGE!r}"
    assert isinstance(notes[0]["fix"], str) and len(notes[0]["fix"]) >= 1, notes[0]
