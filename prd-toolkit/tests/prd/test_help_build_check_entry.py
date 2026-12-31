"""The shipped catalogue's `build-check` entry (docs/prd/prd-toolkit/test-cases/help.yaml)."""
from help_support import json_doc, run


def test_shipped_build_check_entry_names_stack_and_area(tmp_path):
    """@prd T-037.12"""
    r = run(["--json"], tmp_path)
    assert r.exit == 0, r.stderr
    assert r.stderr_bytes == b""

    entries = [c for c in json_doc(r)["commands"] if c["command"] == "build-check"]
    assert len(entries) == 1, entries
    entry = entries[0]

    assert "[--stack <stack> --area <area>]" in entry["usage"]

    exit_codes = entry["exit_codes"]
    assert isinstance(exit_codes, dict), exit_codes
    assert "2" in exit_codes, exit_codes
    assert isinstance(exit_codes["2"], str), exit_codes
    assert "an unknown area or stack" in exit_codes["2"]
