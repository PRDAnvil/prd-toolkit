"""The shipped catalogue's entry on a stack file's Areas table (test-cases/help.yaml, AC-037.13)."""
from help_support import json_doc, run

BOUNDARY_RULE = (
    "Boundary is one or more backticked globs, comma-separated. A glob may overlap one of the area's "
    "`adoption.md` Boundary, but `prd trace` reports a tracked file inside both."
)


def test_stack_areas_entry_states_the_boundary_rule(tmp_path):
    """@prd T-037.13"""
    r = run(["--json"], tmp_path)
    assert r.exit == 0, r.stderr
    assert r.stderr_bytes == b""
    entries = [e for e in json_doc(r)["entries"] if e["key"] == "table.stack_areas"]
    assert len(entries) == 1, f"{len(entries)} entries with the key table.stack_areas"
    items = [item for item in entries[0]["rules"] if item.startswith("Boundary is")]
    assert items == [BOUNDARY_RULE]
