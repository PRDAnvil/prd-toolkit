"""help: the shipped catalogue's entry of the stacks command (FR-037, AC-037.11).

Every input and expected value comes from docs/prd/prd-toolkit/test-cases/help.yaml (T-037.11).
"""
import re

from help_support import json_doc, run

USAGE_WORDS = ("tools", "behind", "cases", "record", "digest")
ARGUMENTS = ("--area", "--status", "--commit")
OUTPUTS = (
    "missing", "to_build", "in_force", "recorded", "digest", "area_not_built", "not_a_requirement",
    "not_recorded", "main_stack", "area_not_listed", "built_header", "bad_commit", "usage", "not_a_prd",
    "no_stacks_folder", "unknown_stack",
)


def assert_texts(entry: dict, key: str, names: tuple) -> None:
    """The object at `key` of the entry has each of `names`, each a string of one or more characters."""
    texts = entry.get(key)
    assert isinstance(texts, dict), f"{key!r} is not an object: {texts!r}"
    for name in names:
        assert name in texts, f"{key!r} has no key {name!r}: {sorted(texts)}"
        assert isinstance(texts[name], str) and texts[name], f"{key}.{name} is {texts[name]!r}"


def test_the_shipped_commands_hold_the_stacks_entry(tmp_path):
    """@prd T-037.11"""
    r = run(["--json"], tmp_path)  # PRD_HELP_DIR unset: the shipped catalogue
    assert r.exit == 0, r.stderr
    assert r.stderr == ""
    entries = [e for e in json_doc(r)["commands"] if e["command"] == "stacks"]
    assert len(entries) == 1, f"{len(entries)} entries whose command is stacks"
    entry = entries[0]
    for word in USAGE_WORDS:
        assert re.search(rf"\b{word}\b", entry["usage"]), f"usage lacks the word {word!r}: {entry['usage']!r}"
    assert_texts(entry, "arguments", ARGUMENTS)
    assert_texts(entry, "outputs", OUTPUTS)
