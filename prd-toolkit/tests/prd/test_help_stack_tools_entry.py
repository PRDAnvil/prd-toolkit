"""The shipped catalogue on `prd stacks tools` and on a stack's settings (docs/prd/prd-toolkit/test-cases/help.yaml)."""
from help_support import at, json_doc, run


def _only(items: list, key: str, value: str) -> dict:
    found = [item for item in items if item.get(key) == value]
    assert len(found) == 1, f"{len(found)} entries whose {key} is {value!r}, not one"
    return found[0]


def test_shipped_catalogue_names_old_and_unknown_tools(tmp_path):
    """@prd T-037.15"""
    r = run(["--json"], tmp_path)
    assert r.exit == 0, r.stderr
    assert r.stderr_bytes == b""
    doc = json_doc(r)

    stacks = _only(at(doc, "commands"), "command", "stacks")
    for name in ("old", "unknown"):
        text = at(stacks, f"outputs.{name}")
        assert isinstance(text, str) and len(text) >= 1, f"outputs.{name} is {text!r}"
    assert "missing, old or unknown" in at(stacks, "exit_codes.1")

    rules = at(_only(at(doc, "entries"), "key", "file.stacks"), "rules")
    setting = "Any other Profile key is a setting, a value the stack's code must hold."
    holding = [rule for rule in rules if setting in rule]
    assert len(holding) == 1, f"{len(holding)} rules of file.stacks hold {setting!r}, not one: {rules!r}"
