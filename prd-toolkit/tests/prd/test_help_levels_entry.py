"""AC-037.10: the shipped catalogue's entries for a stack's levels and a test case's stacks key
(docs/prd/prd-toolkit/test-cases/help.yaml)."""
from help_support import json_doc, run


def test_shipped_catalogue_holds_the_levels_and_stacks_key_entries(tmp_path):
    """@prd T-037.10"""
    r = run(["--json"], tmp_path)
    assert r.exit == 0, r.stderr
    assert r.stderr_bytes == b""
    entries = json_doc(r)["entries"]
    for key in ("table.stack_levels", "case.stacks"):
        found = [entry for entry in entries if entry["key"] == key]
        assert found, f"no entry has the key {key!r}"
        for entry in found:
            checked_by = entry.get("checked_by")
            assert isinstance(checked_by, list), f"{key}: checked_by is {checked_by!r}, not a list"
            assert "stacks" in checked_by, f"{key}: checked_by is {checked_by!r}"
