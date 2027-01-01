"""The shipped catalogue's Components table texts (test-cases/help.yaml; AC-037.18)."""
from help_support import json_doc, run

SECTION = "`## Components`"
MESSAGES = (
    "Components header must be '| Need | Answer | Where | Areas |'",
    "Components: Need is empty",
    "need '<need>' appears twice for the area <area>",
    "need '<need>': Answer '<cell>' is not one of standard, library, component",
    "need '<need>': Where is empty",
    "need '<need>': component '<name>' is not an area this stack builds",
    "need '<need>': Areas is empty",
    "need '<need>': area '<entry>' is not an area this stack builds",
    "need '<need>': component <component> relies on itself: <areas>",
)
UNEXPECTED_SECTION = "unexpected section '## <title>'"


def _one(items: list, what: str):
    assert len(items) == 1, f"{what}: expected exactly one, got {items!r}"
    return items[0]


def test_shipped_catalogue_describes_the_components_table(tmp_path):
    """@prd T-037.18"""
    r = run(["--json"], tmp_path)
    assert r.exit == 0, r.stderr
    assert r.stderr == ""
    doc = json_doc(r)

    entry = _one([e for e in doc["entries"] if e["key"] == "table.stack_components"], "entry table.stack_components")
    assert entry["name"] == "Components table of a stack file"
    assert "stacks" in entry["checked_by"]

    stack_file = _one([e for e in doc["entries"] if e["key"] == "file.stacks"], "entry file.stacks")
    _one([rule for rule in stack_file["rules"] if SECTION in rule], f"file.stacks rules that hold {SECTION}")

    notes = doc["rules"]["stacks"]["notes"]
    for message in MESSAGES:
        note = _one([n for n in notes if n["message"] == message], f"stacks note {message!r}")
        assert isinstance(note["fix"], str) and len(note["fix"]) >= 1, note

    note = _one([n for n in notes if n["message"] == UNEXPECTED_SECTION], f"stacks note {UNEXPECTED_SECTION!r}")
    assert SECTION in note["fix"], note
