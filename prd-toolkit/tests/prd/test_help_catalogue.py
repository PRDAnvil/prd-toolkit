"""The catalogue the help command reads (FR-037), and a vendored copy's answer (FR-039)."""
import os

import yaml

from help_support import (  # noqa: F401  (vendored_fixture registers the fixture `vendored`)
    CATALOGUE_FILES, CLI_YAML, FIX, SHIPPED, assert_json_at, catalogue_folder, json_doc, lines_text, run,
    run_argv, vendored_fixture,
)


def test_catalogue_from_setting(tmp_path):
    """@prd T-037.1"""
    catalogue_folder(tmp_path, "one", {"fields.yaml": lines_text(["- key: a.b", "  name: Only entry",
                                                                  "  what: W", "  why: Y"])})
    r = run(["--json"], tmp_path, env={"PRD_HELP_DIR": f"{tmp_path}/one"})
    assert r.exit == 0, r.stderr
    assert r.stderr == ""
    assert_json_at(json_doc(r), {
        "entries": [{"key": "a.b", "name": "Only entry", "what": "W", "why": "Y"}],
        "settings": {"ALPHA": "What alpha is for."},
        "commands.0.command": "alpha",
    })


def test_shipped_catalogue_when_unset_or_empty(tmp_path):
    """@prd T-037.2"""
    run_1 = run(["--json"], tmp_path)                                # PRD_HELP_DIR unset
    run_2 = run(["--json"], tmp_path, env={"PRD_HELP_DIR": ""})      # PRD_HELP_DIR empty
    # the old setting is not read
    run_3 = run(["--json"], tmp_path, env={"PRD_HELP_FILE": str(FIX / "fields.yaml")})
    for r in (run_1, run_2, run_3):
        assert r.exit == 0, r.stderr
        assert r.stderr == ""
    assert run_1.stdout_bytes == run_2.stdout_bytes
    assert run_1.stdout_bytes == run_3.stdout_bytes
    doc = json_doc(run_1)
    # the shipped catalogue, not the fixture, which has none
    assert any(e.get("key") == "kind.UJ" for e in doc["entries"])
    assert any(c.get("command") == "error resolve" for c in doc["commands"])


def test_shipped_catalogue_covers_the_keys(tmp_path):
    """@prd T-037.3"""
    r = run(["--json"], tmp_path)  # PRD_HELP_DIR unset: the shipped catalogue
    assert r.exit == 0
    assert r.stderr == ""
    entries = json_doc(r)["entries"]
    keys = [e["key"] for e in entries]

    listed = yaml.safe_load(CLI_YAML.read_text(encoding="utf-8"))["prd_help"]["keys"]
    missing = [k for k in listed if k not in keys]
    assert missing == [], f"cli.yaml prd_help.keys with no entry: {missing}"

    assert len(keys) == len(set(keys)), f"duplicate keys: {sorted(k for k in set(keys) if keys.count(k) > 1)}"

    names = {e["key"]: e["name"] for e in entries}
    kinds = ["kind.UJ", "kind.FR", "kind.NFR", "kind.T", "kind.E", "kind.CS"]
    assert [names.get(k) for k in kinds] == [
        "User journey", "Requirement", "Quality requirement", "Test case", "Error", "Change set",
    ]


def test_shipped_catalogue_covers_practices(tmp_path):
    """@prd T-037.4"""
    run_1 = run(["--json"], tmp_path)                 # PRD_HELP_DIR unset: the shipped catalogue
    run_2 = run(["--rule", "practices"], tmp_path)
    for r in (run_1, run_2):
        assert r.exit == 0
        assert r.stderr == ""

    entries = json_doc(run_1)["entries"]
    by_key = {}
    for e in entries:
        by_key.setdefault(e["key"], e)

    assert "kind.S" in by_key, "no entry with the key kind.S"
    assert by_key["kind.S"]["name"] == "Source"
    assert "kind.P" in by_key, "no entry with the key kind.P"
    assert by_key["kind.P"]["name"] == "Practice"

    for key in ("file.practices", "table.sources", "table.practices"):
        assert key in by_key, f"no entry with the key {key}"

    five = ["kind.S", "kind.P", "file.practices", "table.sources", "table.practices"]
    for key in five:
        checked_by = by_key[key].get("checked_by")
        assert isinstance(checked_by, list), f"{key}: checked_by is {checked_by!r}, not a list"
        assert "practices" in checked_by, f"{key}: checked_by {checked_by!r} does not hold practices"

    lines = run_2.stdout_lines
    assert lines, "run_2 printed no stdout line"
    assert lines[0] == "practices (error)"
    last = lines[-1]
    assert last.startswith("Checks: "), f"last line {last!r} does not start with 'Checks: '"
    named = last[len("Checks: "):].split(", ")
    missing = [k for k in five if k not in named]
    assert missing == [], f"Checks line {last!r} does not name {missing}"


def test_shipped_catalogue_covers_stacks(tmp_path):
    """@prd T-037.6"""
    r = run(["--json"], tmp_path)  # PRD_HELP_DIR unset: the shipped catalogue
    assert r.exit == 0
    assert r.stderr == ""
    doc = json_doc(r)

    # the `entries` list holds an entry with each of the four keys
    four = ["file.stacks", "table.deliverables", "table.stack_areas", "table.built"]
    by_key = {}
    for e in doc["entries"]:
        by_key.setdefault(e["key"], e)
    for key in four:
        assert key in by_key, f"no entry with the key {key}"

    # each of those four entries has a `checked_by` list that holds `stacks`
    for key in four:
        checked_by = by_key[key].get("checked_by")
        assert isinstance(checked_by, list), f"{key}: checked_by is {checked_by!r}, not a list"
        assert "stacks" in checked_by, f"{key}: checked_by {checked_by!r} does not hold stacks"

    # the `rules` object holds stacks, with the severity `error`, a `why` of one or more characters
    # and a `notes` list of one or more items
    rules = doc["rules"]
    assert isinstance(rules, dict), rules
    assert "stacks" in rules, sorted(rules)
    rule = rules["stacks"]
    assert rule.get("severity") == "error", rule
    why = rule.get("why")
    assert isinstance(why, str) and len(why) >= 1, rule
    notes = rule.get("notes")
    assert isinstance(notes, list) and len(notes) >= 1, rule


def test_vendored_copy_answers_the_same(tmp_path, vendored):
    """@prd T-039.1"""
    run_1 = run(["--json"], tmp_path, script=vendored / "prd_help.py")
    run_2 = run(["--json"], tmp_path)
    for r in (run_1, run_2):
        assert r.exit == 0, r.stderr
        assert r.stderr == ""
    assert run_1.stdout_bytes == run_2.stdout_bytes
    copied = vendored / "help"
    assert copied.is_dir(), f"{copied} is not a folder"
    assert sorted(os.listdir(copied)) == sorted(CATALOGUE_FILES)
    for name in CATALOGUE_FILES:
        assert (copied / name).is_file(), name
        assert (copied / name).read_bytes() == (SHIPPED / name).read_bytes(), name
    assert not os.path.lexists(vendored / "help.yaml")


def test_vendored_launcher_answers_the_same(tmp_path, vendored):
    """@prd T-039.2"""
    launcher = vendored / "prd"
    run_1 = run_argv([launcher, "help", "--command", "error resolve", "--json"], tmp_path)
    run_2 = run(["--command", "error resolve", "--json"], tmp_path)
    run_3 = run_argv([launcher, "help", "--rule", "test-refs"], tmp_path)
    run_4 = run(["--rule", "test-refs"], tmp_path)
    for i, r in enumerate((run_1, run_2, run_3, run_4), start=1):
        assert r.exit == 0, f"run_{i}: {r.stderr}"
        assert r.stderr == "", f"run_{i}"
    assert run_1.stdout_bytes == run_2.stdout_bytes
    assert run_3.stdout_bytes == run_4.stdout_bytes
    commands = json_doc(run_2)["commands"]
    assert len(commands) == 1, commands
    assert commands[0]["command"] == "error resolve"
    lines = run_4.stdout_lines
    assert lines and lines[0] == "test-refs (error)", run_4.stdout
    assert "Notes:" in lines, run_4.stdout
