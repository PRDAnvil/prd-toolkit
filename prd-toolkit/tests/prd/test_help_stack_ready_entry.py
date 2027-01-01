"""The shipped catalogue's `stacks ready` texts (docs/prd/prd-toolkit/test-cases/help.yaml, FR-037)."""
from help_support import json_doc, run

USAGE = "ready <prd folder> <stack> --area AREA"
PRACTICES_RULE = (
    "`Practices` holds only `none (<reason>)`, the owner's decision that this stack's code needs no practices."
)
PRACTICES_MESSAGE = "Profile: Practices: must be 'none (<reason>)'; got '<text>'"


def _only(items: list, what: str):
    assert len(items) == 1, f"{what}: expected exactly one, got {items!r}"
    return items[0]


def _is_text(value) -> bool:
    return isinstance(value, str) and len(value) >= 1


def test_shipped_catalogue_describes_stacks_ready(tmp_path):
    """@prd T-037.16"""
    r = run(["--json"], tmp_path)
    assert r.exit == 0, r.stderr
    assert r.stderr == ""
    doc = json_doc(r)

    command = _only([c for c in doc["commands"] if c["command"] == "stacks"], "commands entry `stacks`")
    assert USAGE in command["usage"]
    assert _is_text(command["outputs"]["refused"])
    assert "ready" in command["exit_codes"]["1"]

    entry = _only([e for e in doc["entries"] if e["key"] == "file.stacks"], "entries entry `file.stacks`")
    _only([rule for rule in entry["rules"] if PRACTICES_RULE in rule], "`file.stacks` rule on Practices")

    note = _only([n for n in doc["rules"]["stacks"]["notes"] if n["message"] == PRACTICES_MESSAGE],
                 "`stacks` note on Practices")
    assert _is_text(note["fix"])
