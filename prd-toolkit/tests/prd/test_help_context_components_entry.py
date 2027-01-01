"""The shipped catalogue's texts on a pack's components (docs/prd/prd-toolkit/test-cases/help.yaml, FR-037)."""
from help_support import json_doc, run

IMPLEMENT_PARTS = "requirements, components, cited code"


def _command(doc: dict, name: str) -> dict:
    found = [c for c in doc["commands"] if c["command"] == name]
    assert len(found) == 1, f"commands entry `{name}`: expected exactly one, got {found!r}"
    return found[0]


def test_shipped_catalogue_describes_a_packs_components(tmp_path):
    """@prd T-037.20"""
    r = run(["--json"], tmp_path)
    assert r.exit == 0, r.stderr
    assert r.stderr == ""
    doc = json_doc(r)

    context = _command(doc, "context")
    for key in ("stack_components_item", "components_part"):
        value = context["outputs"][key]
        assert isinstance(value, str) and len(value) >= 1, f"outputs.{key}: {value!r}"
    parts = context["details"]["implement_parts"]
    assert isinstance(parts, str) and IMPLEMENT_PARTS in parts, parts

    assert "Components table" in _command(doc, "stacks")["outputs"]["refused"]
