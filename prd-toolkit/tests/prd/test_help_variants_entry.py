"""AC-037.8: the shipped catalogue describes the Variants table and the status report's Variants part."""
from help_support import json_doc, run


def test_the_shipped_catalogue_describes_the_variants(tmp_path):
    """@prd T-037.8"""
    r = run(["--json"], tmp_path)
    assert r.exit == 0, r.stderr
    assert r.stderr == ""
    doc = json_doc(r)

    entries = [e for e in doc["entries"] if e["key"] == "table.variants"]
    assert entries, "`entries` holds no entry with the key table.variants"
    assert any("stacks" in e.get("checked_by", []) for e in entries), entries

    status = [c for c in doc["commands"] if c["command"] == "status"]
    assert len(status) == 1, f"{len(status)} entries of `commands` are `status`, not 1"
    outputs = status[0].get("outputs", {})
    for key in ("variants_part", "variants_line", "json_variants"):
        assert key in outputs, f"the status entry's `outputs` has no key {key}: {list(outputs)}"
        text = outputs[key]
        assert isinstance(text, str) and len(text) >= 1, f"outputs.{key} is {text!r}"
