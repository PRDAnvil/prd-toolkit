"""The help command's JSON document and its interface number (FR-035)."""
from help_support import RULES, assert_json_at, json_doc, json_equal, keys_at, run


def test_json_document(tmp_path):
    """@prd T-035.1"""
    r = run(["--json"], tmp_path, catalogue=True)
    assert r.exit == 0
    assert r.stderr == ""
    doc = json_doc(r)
    assert keys_at(doc, "") == ["interface", "kind", "entries", "rules", "commands", "settings"]
    assert keys_at(doc, "entries.0") == ["key", "name", "what", "why", "rules", "checked_by", "see"]
    assert keys_at(doc, "entries.1") == ["key", "name", "what", "why"]
    assert keys_at(doc, "entries.2") == ["key", "name", "what", "why", "checked_by"]
    assert keys_at(doc, "rules.ac-ears") == ["severity", "description", "why"]
    assert keys_at(doc, "rules.test-refs") == ["severity", "description", "why", "notes"]
    assert keys_at(doc, "rules.vague-word") == ["severity", "description"]
    assert keys_at(doc, "commands.0") == [
        "command", "stage", "what", "when", "usage", "covers", "arguments", "exit_codes", "outputs",
    ]
    assert keys_at(doc, "commands.0.exit_codes") == ["0", "1"]
    assert keys_at(doc, "commands.1") == ["command", "stage", "what", "when", "usage", "covers"]
    assert keys_at(doc, "commands.2") == ["command", "stage", "what", "when", "usage", "covers", "details"]
    assert keys_at(doc, "commands.3") == ["command", "internal", "what", "covers", "details"]
    assert_json_at(doc, {
        "interface": 1,
        "kind": "help",
        "entries": [
            {
                "key": "block.ac",
                "name": "Acceptance criterion",
                "what": "One testable statement of what the system does.",
                "why": "Each criterion gets a test case.",
                "rules": ["`- AC-nnn.n <text>`, where nnn is the requirement's number.",
                          "The text starts with an EARS opener."],
                "checked_by": ["ac-ears", "platform-word"],
                "see": "Requirement blocks",
            },
            {"key": "kind.FR", "name": "Requirement", "what": "One thing the system does.",
             "why": "A build is verified against it."},
            {"key": "marker.assumption", "name": "Assumption marker",
             "what": "A guess the author made — written where it applies.",
             "why": "An open assumption blocks approval.", "checked_by": ["ac-ears"]},
        ],
        "rules.ac-ears.severity": "error",
        "rules.ac-ears.why": "A criterion that does not open as EARS cannot be read as one testable statement.",
        "rules.platform-word.severity": "warn",
        "rules.test-refs.notes": [
            {"message": "<T-id>: fixture '<name>' is not in the Fixtures table of testing.md",
             "fix": "Add a row for it to the Fixtures table."},
        ],
        "commands.0": {
            "command": "alpha",
            "stage": "inspect",
            "what": "Checks a folder.",
            "when": "After every edit.",
            "usage": "prd alpha [--json] <folder> | prd alpha --list",
            "covers": ["tool_a.invocation", "tool_a.arguments", "tool_a.output", "tool_a.exit_codes"],
            "arguments": {"folder": "The folder to check.", "--json": "Prints one JSON document — for a program."},
            "exit_codes": {"0": "Clean.", "1": "At least one finding. Fix each one."},
            "outputs": {"finding": "One problem, as `<file>:<line>`, and what is wrong."},
        },
        "commands.1": {"command": "alpha run", "stage": "inspect", "what": "Runs the check once.",
                       "when": "Before a commit.", "usage": "prd alpha run <folder>", "covers": []},
        "commands.3": {"command": "inner", "internal": True, "what": "A piece nobody types.",
                       "covers": ["tool_c"], "details": {"reads": "What it reads."}},
        "settings": {"ALPHA": "What alpha is for."},
    })
    # The dash as itself, in UTF-8 (the bytes e2 80 94), never as a \u escape.
    assert "made — written" in r.stdout
    assert b"made \xe2\x80\x94 written" in r.stdout_bytes
    assert "\\u2014" not in r.stdout
    assert list(doc["rules"].keys()) == RULES


def test_json_with_key_rule_or_command(tmp_path):
    """@prd T-035.2"""
    run_1 = run(["--json", "--key", "kind.FR"], tmp_path, catalogue=True)
    run_2 = run(["--json", "--rule", "ac-ears"], tmp_path, catalogue=True)
    run_3 = run(["--json", "--rule", "vague-word"], tmp_path, catalogue=True)  # no entry of the fixture names it
    run_4 = run(["--json"], tmp_path, catalogue=True)
    run_5 = run(["--json", "--command", "alpha"], tmp_path, catalogue=True)
    run_6 = run(["--json", "--command", "inner"], tmp_path, catalogue=True)
    for r in (run_1, run_2, run_3, run_4, run_5, run_6):
        assert r.exit == 0, r.stderr
        assert r.stderr == ""
    doc_1, doc_2, doc_3, doc_4, doc_5, doc_6 = (
        json_doc(r) for r in (run_1, run_2, run_3, run_4, run_5, run_6))

    assert_json_at(doc_1, {"entries": [{"key": "kind.FR", "name": "Requirement",
                                        "what": "One thing the system does.",
                                        "why": "A build is verified against it."}]})

    assert keys_at(doc_2, "rules") == ["ac-ears"]
    assert_json_at(doc_2, {"entries.0.key": "block.ac", "entries.1.key": "marker.assumption",
                           "rules.ac-ears.severity": "error"})

    assert keys_at(doc_3, "rules") == ["vague-word"]
    assert_json_at(doc_3, {"entries": []})

    # run_1's rules, commands and settings equal run_4's
    for part in ("rules", "commands", "settings"):
        assert json_equal(doc_1[part], doc_4[part]), part
    # run_2's entries: exactly entries 0 and 2 of run_4's
    assert len(doc_2["entries"]) == 2
    assert json_equal(doc_2["entries"], [doc_4["entries"][0], doc_4["entries"][2]])
    # run_2's rules.ac-ears, commands and settings equal run_4's
    assert json_equal(doc_2["rules"]["ac-ears"], doc_4["rules"]["ac-ears"])
    for part in ("commands", "settings"):
        assert json_equal(doc_2[part], doc_4[part]), part
    # run_5's commands: objects 0 and 1 of run_4's (alpha, then alpha run); the other parts whole
    assert len(doc_5["commands"]) == 2
    assert json_equal(doc_5["commands"], [doc_4["commands"][0], doc_4["commands"][1]])
    for part in ("entries", "rules", "settings"):
        assert json_equal(doc_5[part], doc_4[part]), part
    # run_6's commands: object 3 of run_4's
    assert len(doc_6["commands"]) == 1
    assert json_equal(doc_6["commands"], [doc_4["commands"][3]])


def test_json_equals_1(tmp_path):
    """@prd T-035.3"""
    run_1 = run(["--json=1"], tmp_path, catalogue=True)
    run_2 = run(["--json"], tmp_path, catalogue=True)
    for r in (run_1, run_2):
        assert r.exit == 0
        assert r.stderr == ""
    assert run_1.stdout_bytes == run_2.stdout_bytes


def test_interface(tmp_path):
    """@prd T-035.4"""
    runs = [
        run(["--interface"], tmp_path),
        run(["--interface", "--json=2"], tmp_path),
        # the folder does not exist
        run(["--interface", "--key", "nothing"], tmp_path,
            env={"PRD_HELP_DIR": f"{tmp_path}/missing"}),
    ]
    for r in runs:
        assert r.exit == 0
        assert r.stderr == ""
        assert r.stdout == "1\n"
