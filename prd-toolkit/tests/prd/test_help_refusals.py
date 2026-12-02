"""What the help command refuses, and how it says so (FR-036)."""
import os

import pytest

from help_support import catalogue_folder, json_doc, json_equal, lines_text, run

USAGE = "usage: prd_help.py [-h] [--key KEY | --rule RULE | --command COMMAND] [--json] [--interface]\n"


def _with(t, name, *args):
    """A run with PRD_HELP_DIR=<tmp>/<name>, the value as given."""
    return run(list(args), t, env={"PRD_HELP_DIR": f"{t}/{name}"})


def test_unknown_key_rule_or_command(tmp_path):
    """@prd T-036.1"""
    run_1 = run(["--key", "block.nothing"], tmp_path, catalogue=True)
    run_2 = run(["--rule", "no-such-rule"], tmp_path, catalogue=True)
    run_3 = run(["--command", "nope"], tmp_path, catalogue=True)
    # no entry is alpha x; the words are named as given
    run_4 = run(["--command", "alpha  x"], tmp_path, catalogue=True)

    for r, line in (
        (run_1, "prd_help: no entry 'block.nothing'\n"),
        (run_2, "prd_help: no rule 'no-such-rule'\n"),
        (run_3, "prd_help: no command 'nope'\n"),
        (run_4, "prd_help: no command 'alpha  x'\n"),
    ):
        assert r.exit == 2, r.stderr
        assert r.stdout == ""
        assert r.stderr == line


def test_usage_errors(tmp_path):
    """@prd T-036.2"""
    case_env = {"COLUMNS": "40"}
    run_1 = run(["--key", "block.ac", "--rule", "ac-ears"], tmp_path, catalogue=True, case_env=case_env)
    run_2 = run(["--bogus"], tmp_path, catalogue=True, case_env=case_env)
    run_3 = run(["extra"], tmp_path, catalogue=True, case_env=case_env)
    run_4 = run(["--rule", "ac-ears", "--command", "alpha"], tmp_path, catalogue=True, case_env=case_env)
    for r in (run_1, run_2, run_3, run_4):
        assert r.exit == 2
        assert r.stdout == ""
    assert run_1.stderr == USAGE + "prd_help.py: error: argument --rule: not allowed with argument --key\n"
    assert run_2.stderr == USAGE + "prd_help.py: error: unrecognized arguments: --bogus\n"
    assert run_3.stderr == USAGE + "prd_help.py: error: unrecognized arguments: extra\n"
    assert run_4.stderr == USAGE + "prd_help.py: error: argument --command: not allowed with argument --rule\n"


def test_fields_file_that_cannot_be_used(tmp_path):
    """@prd T-036.3"""
    t = tmp_path
    f = "fields.yaml"
    catalogue_folder(t, "b2", {f: "key: a.b\n"})
    catalogue_folder(t, "b3", {f: lines_text(["- key: a.b", "  name: A", "  what: W"])})
    catalogue_folder(t, "b4", {f: lines_text(["- key: a.b", "  name: A", "  what: W", "  why: Y",
                                              "- key: a.b", "  name: B", "  what: W", "  why: Y"])})
    catalogue_folder(t, "b5", {f: lines_text(["- key: a.b", "  name: A", "  what: W", "  why: Y",
                                              "  checked_by: [ac-ears, no-such-rule]"])})
    catalogue_folder(t, "b6", {f: lines_text(["- ["])})
    catalogue_folder(t, "b7", {f: lines_text(["- just text"])})
    catalogue_folder(t, "b8", {f: lines_text(["- key: a.b", "  name: A", "  what: W", "  why: Y",
                                              "  rules: one rule"])})
    catalogue_folder(t, "b9", {f: lines_text(["- key: a.b", "  name: A", "  what: W", "  why: Y",
                                              "  see: [a, b]"])})
    catalogue_folder(t, "b10", {f: lines_text(["- key: a.b", '  name: ""', "  what: W", "  why: Y"])})

    runs = [
        _with(t, "b1"),                       # the folder does not exist
        _with(t, "b2"),
        _with(t, "b3", "--key", "a.b"),
        _with(t, "b4", "--rule", "ac-ears"),
        _with(t, "b5"),
        _with(t, "b6"),
        _with(t, "b7"),
        _with(t, "b8"),
        _with(t, "b9"),
        _with(t, "b10", "--key", "nothing"),  # the catalogue wins over the unknown key
    ]
    for r in runs:
        assert r.exit == 2, r.stderr
        assert r.stdout == ""
        assert "Traceback" not in r.stderr

    assert runs[0].stderr == f"prd_help: {t}/b1/fields.yaml: no such file\n"
    assert runs[1].stderr == f"prd_help: {t}/b2/fields.yaml: top level must be a list\n"
    assert runs[2].stderr == f"prd_help: {t}/b3/fields.yaml: entry 1: missing 'why'\n"
    assert runs[3].stderr == f"prd_help: {t}/b4/fields.yaml: entry 2: duplicate key 'a.b'\n"
    assert runs[4].stderr == f"prd_help: {t}/b5/fields.yaml: entry 1: checked_by names no rule 'no-such-rule'\n"
    run_6_lines = runs[5].stderr_lines
    assert len(run_6_lines) == 1, runs[5].stderr
    assert run_6_lines[0].startswith(f"prd_help: {t}/b6/fields.yaml: YAML parse error: "), runs[5].stderr
    assert runs[6].stderr == f"prd_help: {t}/b7/fields.yaml: entry 1: must be a mapping\n"
    assert runs[7].stderr == f"prd_help: {t}/b8/fields.yaml: entry 1: 'rules' must be a list of strings\n"
    assert runs[8].stderr == f"prd_help: {t}/b9/fields.yaml: entry 1: 'see' must be a string\n"
    assert runs[9].stderr == f"prd_help: {t}/b10/fields.yaml: entry 1: missing 'name'\n"


def test_json_refusals(tmp_path):
    """@prd T-036.4"""
    t = tmp_path
    catalogue_folder(t, "b2", {"fields.yaml": "key: a.b\n"})
    catalogue_folder(t, "c2", {"commands.yaml": "commands: {}\n"})
    run_1 = run(["--json", "--key", "block.nothing"], t, catalogue=True)
    run_2 = run(["--json", "--rule", "no-such-rule"], t, catalogue=True)
    run_3 = run(["--json", "--bogus"], t, catalogue=True)
    run_4 = run(["--json"], t, catalogue=True, env={"PRD_HELP_DIR": f"{t}/b2"})
    run_5 = run(["--json", "--command", "nope"], t, catalogue=True)
    run_6 = run(["--json"], t, catalogue=True, env={"PRD_HELP_DIR": f"{t}/c2"})
    for r in (run_1, run_2, run_3, run_4, run_5, run_6):
        assert r.exit == 2, r.stderr

    assert json_equal(json_doc(run_1), {"interface": 1, "kind": "help", "error": "no entry 'block.nothing'"})
    assert run_1.stderr == "prd_help: no entry 'block.nothing'\n"

    assert json_equal(json_doc(run_2), {"interface": 1, "kind": "help", "error": "no rule 'no-such-rule'"})
    assert run_2.stderr == "prd_help: no rule 'no-such-rule'\n"

    assert json_equal(json_doc(run_3), {"interface": 1, "kind": "help", "error": "unrecognized arguments: --bogus"})
    assert run_3.stderr_lines, run_3.stderr
    assert run_3.stderr_lines[0].startswith("usage: prd_help.py"), run_3.stderr
    assert run_3.stderr_lines[-1] == "prd_help.py: error: unrecognized arguments: --bogus"

    assert json_equal(json_doc(run_4), {"interface": 1, "kind": "help",
                                        "error": f"{t}/b2/fields.yaml: top level must be a list"})
    assert run_4.stderr == f"prd_help: {t}/b2/fields.yaml: top level must be a list\n"

    assert json_equal(json_doc(run_5), {"interface": 1, "kind": "help", "error": "no command 'nope'"})
    assert run_5.stderr == "prd_help: no command 'nope'\n"

    message = f"{t}/c2/commands.yaml: top level must be a mapping with a 'commands' list"
    assert json_equal(json_doc(run_6), {"interface": 1, "kind": "help", "error": message})
    assert run_6.stderr == f"prd_help: {message}\n"


def test_unsupported_interface(tmp_path):
    """@prd T-036.5"""
    # the folder does not exist, and is not read
    r = run(["--json=2"], tmp_path, env={"PRD_HELP_DIR": f"{tmp_path}/missing"})
    assert r.exit == 2
    assert json_equal(json_doc(r), {"interface": 1, "kind": "help",
                                    "error": "unsupported interface 2; this toolkit speaks 1"})
    assert r.stderr == "prd_help: unsupported interface 2; this toolkit speaks 1\n"


def test_catalogue_that_cannot_be_read(tmp_path):
    """@prd T-036.6"""
    t = tmp_path
    folder = catalogue_folder(t, "b11", {"fields.yaml": lines_text(["- key: a.b", "  name: A", "  what: W",
                                                                    "  why: Y"])})
    fields = folder / "fields.yaml"
    os.chmod(fields, 0)
    try:
        if os.access(fields, os.R_OK):
            # The case's note: a runner that reads every file (such as root) can read it.
            pytest.skip("b11/fields.yaml can be read on this runner (os.access R_OK is true after chmod 0)")
        run_1 = _with(t, "b11")
        run_2 = _with(t, "b11", "--key", "a.b")
        run_3 = _with(t, "b11", "--json")
    finally:
        os.chmod(fields, 0o600)

    for r in (run_1, run_2, run_3):
        assert r.exit == 2
        assert r.stderr == f"prd_help: {t}/b11/fields.yaml: cannot read: Permission denied\n"
    assert run_1.stdout == ""
    assert run_2.stdout == ""
    assert json_equal(json_doc(run_3), {"interface": 1, "kind": "help",
                                        "error": f"{t}/b11/fields.yaml: cannot read: Permission denied"})


def test_commands_file_that_cannot_be_used(tmp_path):
    """@prd T-036.7"""
    t = tmp_path
    c = "commands.yaml"
    # c1 holds FIX's fields.yaml and findings.yaml only, so no commands.yaml
    catalogue_folder(t, "c1", copy=("fields.yaml", "findings.yaml"))
    catalogue_folder(t, "c2", {c: "commands: {}\n"})
    catalogue_folder(t, "c3", {c: lines_text(["commands: []", "settings: [a]"])})
    catalogue_folder(t, "c4", {c: lines_text(["commands:", "  - what: W", "    covers: []"])})
    catalogue_folder(t, "c5", {c: lines_text(["commands:", "  - command: a", "    what: W"])})
    catalogue_folder(t, "c6", {c: lines_text(["commands:", "  - command: a", "    what: W", "    covers: []",
                                              "    stage: [x]"])})
    catalogue_folder(t, "c7", {c: lines_text(["commands:", "  - command: a", "    what: W", "    covers: []",
                                              '    internal: "yes"'])})
    catalogue_folder(t, "c8", {c: lines_text(["commands:", "  - command: a", "    what: W", "    covers: []",
                                              "    exit_codes: [0]"])})
    catalogue_folder(t, "c9", {c: lines_text(["commands:", "  - command: a", "    what: W", "    covers: []",
                                              "  - command: a", "    what: X", "    covers: []"])})
    catalogue_folder(t, "c10", {c: "commands: {}\n", "findings.yaml": "[a]\n"})

    runs = [
        _with(t, "c1"),
        _with(t, "c2"),
        _with(t, "c3"),
        _with(t, "c4"),
        _with(t, "c5"),
        _with(t, "c6"),
        _with(t, "c7"),
        _with(t, "c8", "--key", "block.ac"),
        _with(t, "c9", "--command", "nothing"),  # the catalogue wins over the unknown command
        _with(t, "c10"),                         # both broken: commands.yaml is named
    ]
    for r in runs:
        assert r.exit == 2, r.stderr
        assert r.stdout == ""
        assert "Traceback" not in r.stderr

    expected = [
        f"prd_help: {t}/c1/commands.yaml: no such file\n",
        f"prd_help: {t}/c2/commands.yaml: top level must be a mapping with a 'commands' list\n",
        f"prd_help: {t}/c3/commands.yaml: 'settings' must be a mapping of names to strings\n",
        f"prd_help: {t}/c4/commands.yaml: command 1: missing 'command'\n",
        f"prd_help: {t}/c5/commands.yaml: command 1: 'covers' must be a list of strings\n",
        f"prd_help: {t}/c6/commands.yaml: command 1: 'stage' must be a string\n",
        f"prd_help: {t}/c7/commands.yaml: command 1: 'internal' must be true or false\n",
        f"prd_help: {t}/c8/commands.yaml: command 1: 'exit_codes' must be a mapping of names to strings\n",
        f"prd_help: {t}/c9/commands.yaml: command 2: duplicate command 'a'\n",
        f"prd_help: {t}/c10/commands.yaml: top level must be a mapping with a 'commands' list\n",
    ]
    for i, (r, line) in enumerate(zip(runs, expected), start=1):
        assert r.stderr == line, f"run_{i}"


def test_findings_file_that_cannot_be_used(tmp_path):
    """@prd T-036.8"""
    t = tmp_path
    f = "findings.yaml"
    catalogue_folder(t, "d1", {f: "[a]\n"})
    catalogue_folder(t, "d2", {f: "ac-ears: why\n"})
    catalogue_folder(t, "d3", {f: "no-such-rule: {why: W}\n"})
    catalogue_folder(t, "d4", {f: "ac-ears: {why: [W]}\n"})
    catalogue_folder(t, "d5", {f: "ac-ears: {why: W, notes: [{message: M}]}\n"})
    catalogue_folder(t, "d6", {f: "{}\n"})

    run_1 = _with(t, "d1")
    run_2 = _with(t, "d2")
    run_3 = _with(t, "d3")
    run_4 = _with(t, "d4", "--rule", "ac-ears")
    run_5 = _with(t, "d5", "--json")
    run_6 = _with(t, "d6", "--rule", "test-refs")  # an empty mapping can be used

    for i, (r, line) in enumerate((
        (run_1, f"prd_help: {t}/d1/findings.yaml: top level must be a mapping\n"),
        (run_2, f"prd_help: {t}/d2/findings.yaml: rule 'ac-ears': must be a mapping\n"),
        (run_3, f"prd_help: {t}/d3/findings.yaml: rule 'no-such-rule': names no registered rule\n"),
        (run_4, f"prd_help: {t}/d4/findings.yaml: rule 'ac-ears': 'why' must be a string\n"),
    ), start=1):
        assert r.exit == 2, f"run_{i}: {r.stderr}"
        assert r.stdout == "", f"run_{i}"
        assert r.stderr == line, f"run_{i}"

    message = (f"{t}/d5/findings.yaml: rule 'ac-ears': 'notes' must be a list of mappings "
               "with a 'message' and a 'fix'")
    assert run_5.exit == 2, run_5.stderr
    assert json_equal(json_doc(run_5), {"interface": 1, "kind": "help", "error": message})
    assert run_5.stderr == f"prd_help: {message}\n"

    assert run_6.exit == 0, run_6.stderr
    assert run_6.stderr == ""
    # with an empty findings.yaml the rule has no Why or Notes line, and no fields.yaml entry of FIX names it
    assert len(run_6.stdout_lines) == 2, run_6.stdout
    assert run_6.stdout_lines[0] == "test-refs (error)"
