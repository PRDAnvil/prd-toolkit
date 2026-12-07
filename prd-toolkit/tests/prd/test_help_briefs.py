"""The shipped help catalogue's brief entries (FR-037, AC-037.5)."""
from help_support import json_doc, run

BRIEF_COMMANDS = ["brief", "brief scope", "brief check", "brief render", "brief collect"]
BRIEF_RULES = ["brief-claim-unmarked", "brief-figure", "brief-front-matter", "brief-id-unknown",
               "brief-pack-block", "brief-question", "brief-sections"]
BRIEF_COVERS = ["prd_brief.invocation", "prd_brief.arguments", "prd_brief.encoding", "prd_brief.output",
                "prd_brief.rules", "prd_brief.exit_codes"]


def test_shipped_catalogue_holds_the_brief_commands_and_rules(tmp_path):
    """@prd T-037.5"""
    r = run(["--json"], tmp_path)  # PRD_HELP_DIR unset: the shipped catalogue
    assert r.exit == 0
    assert r.stderr == ""
    doc = json_doc(r)

    commands = doc["commands"]
    assert isinstance(commands, list), commands
    values = [c.get("command") if isinstance(c, dict) else None for c in commands]
    # the five command values, each once, in that order
    for name in BRIEF_COMMANDS:
        assert values.count(name) == 1, (name, values)
    positions = [values.index(name) for name in BRIEF_COMMANDS]
    assert positions == sorted(positions), (positions, values)

    # each of those five entries has a `what` of one or more characters
    entries = {name: commands[pos] for pos, name in zip(positions, BRIEF_COMMANDS)}
    for name, entry in entries.items():
        what = entry.get("what")
        assert isinstance(what, str) and len(what) >= 1, (name, entry)

    # the `covers` of `brief` holds the six prd_brief keys, each once, and no other item
    covers = entries["brief"].get("covers")
    assert isinstance(covers, list), entries["brief"]
    assert sorted(covers) == sorted(BRIEF_COVERS), covers
    for item in BRIEF_COVERS:
        assert covers.count(item) == 1, (item, covers)

    # the `covers` of each of the four subcommand entries is an empty list
    for name in BRIEF_COMMANDS[1:]:
        assert entries[name].get("covers") == [], (name, entries[name])

    # the seven brief rules, each with a `why` of one or more characters and a `notes` list of one or more items
    rules = doc["rules"]
    assert isinstance(rules, dict), rules
    for name in BRIEF_RULES:
        assert name in rules, (name, sorted(rules))
        rule = rules[name]
        why = rule.get("why")
        assert isinstance(why, str) and len(why) >= 1, (name, rule)
        notes = rule.get("notes")
        assert isinstance(notes, list) and len(notes) >= 1, (name, rule)
