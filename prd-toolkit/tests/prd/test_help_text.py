"""The help command's text output: the index (FR-033), one entry, one rule and one command (FR-034)."""
from help_support import json_doc, run


def test_index(tmp_path):
    """@prd T-033.1"""
    r = run([], tmp_path, catalogue=True)
    assert r.exit == 0
    assert r.stderr == ""
    assert r.stdout_lines == [
        "alpha  inspect", "alpha run  inspect", "beta  change", "inner  internal", "",
        "block.ac  Acceptance criterion", "kind.FR  Requirement", "marker.assumption  Assumption marker", "",
        "ac-ears  error", "ac-has-test  error", "assumption-indexed  error", "brief-claim-unmarked  error",
        "brief-figure  error", "brief-front-matter  error", "brief-id-unknown  error", "brief-pack-block  error",
        "brief-question  error", "brief-sections  error", "change-sets  error",
        "classified-fixtures  error", "contracts-valid  error", "deny-tested  error", "drift-rows  error",
        "error-codes  error", "error-entries  error", "fr-has-ac  error", "frontmatter  error",
        "glossary-synonym  error", "id-claimed  warn", "id-format  error", "id-removed-reused  error",
        "id-unique  error",
        "index-consistent  error", "judged-case  error", "language-table  error", "links-format  error",
        "markers-open  error", "nfr-bound  error", "open-questions-empty  error", "pack-resolves  error",
        "placeholder  error", "platform-word  warn", "practices  error", "production-gate  error",
        "registries  error",
        "runbook-env  error", "runbook-steps  error", "runbook-tests  error", "schema-refs  error",
        "sections  error", "snapshot-cited  error", "stacks  error", "sufficiency  error",
        "test-cases-consistent  error",
        "test-level  error", "test-refs  error", "upstream-refs  error", "vague-word  error",
    ]


def test_key_with_every_part(tmp_path):
    """@prd T-034.1"""
    run_1 = run(["--key", "block.ac"], tmp_path, catalogue=True)
    run_2 = run(["--json"], tmp_path, catalogue=True)
    for r in (run_1, run_2):
        assert r.exit == 0
        assert r.stderr == ""
    doc = json_doc(run_2)
    assert run_1.stdout_lines == [
        "Acceptance criterion (block.ac)",
        "What: One testable statement of what the system does.",
        "Why: Each criterion gets a test case.",
        "Rules:",
        "- `- AC-nnn.n <text>`, where nnn is the requirement's number.",
        "- The text starts with an EARS opener.",
        "Checked by:",
        "- ac-ears: " + doc["rules"]["ac-ears"]["description"],
        "- platform-word: " + doc["rules"]["platform-word"]["description"],
        "See: Requirement blocks",
    ]


def test_key_with_no_optional_part(tmp_path):
    """@prd T-034.2"""
    r = run(["--key", "kind.FR"], tmp_path, catalogue=True)
    assert r.exit == 0
    assert r.stderr == ""
    assert r.stdout_lines == [
        "Requirement (kind.FR)",
        "What: One thing the system does.",
        "Why: A build is verified against it.",
    ]


def test_rule(tmp_path):
    """@prd T-034.3"""
    run_1 = run(["--rule", "ac-ears"], tmp_path, catalogue=True)
    # neither an entry of the fixture nor its findings.yaml names it
    run_2 = run(["--rule", "vague-word"], tmp_path, catalogue=True)
    run_3 = run(["--rule", "platform-word"], tmp_path, catalogue=True)
    run_4 = run(["--json"], tmp_path, catalogue=True)
    # findings.yaml gives it a why and one note; no entry names it
    run_5 = run(["--rule", "test-refs"], tmp_path, catalogue=True)
    for r in (run_1, run_2, run_3, run_4, run_5):
        assert r.exit == 0
        assert r.stderr == ""
    rules = json_doc(run_4)["rules"]
    assert run_1.stdout_lines == [
        "ac-ears (error)",
        rules["ac-ears"]["description"],
        "Why: A criterion that does not open as EARS cannot be read as one testable statement.",
        "Checks: block.ac, marker.assumption",
    ]
    assert run_2.stdout_lines == [
        "vague-word (error)",
        rules["vague-word"]["description"],
    ]
    assert run_3.stdout_lines == [
        "platform-word (warn)",
        rules["platform-word"]["description"],
        "Checks: block.ac",
    ]
    assert run_5.stdout_lines == [
        "test-refs (error)",
        rules["test-refs"]["description"],
        "Why: A test case is the tester's whole brief.",
        "Notes:",
        "- <T-id>: fixture '<name>' is not in the Fixtures table of testing.md",
        "  Fix: Add a row for it to the Fixtures table.",
    ]


def test_command(tmp_path):
    """@prd T-034.4"""
    run_1 = run(["--command", "alpha"], tmp_path, catalogue=True)
    # white space around and between the words: one argument, as shlex.split gives it
    run_2 = run(["--command", "  alpha   run "], tmp_path, catalogue=True)
    run_3 = run(["--command", "beta"], tmp_path, catalogue=True)
    run_4 = run(["--command", "inner"], tmp_path, catalogue=True)
    for r in (run_1, run_2, run_3, run_4):
        assert r.exit == 0, r.stderr
        assert r.stderr == ""
    assert run_1.stdout_lines == [
        "alpha (inspect)", "What: Checks a folder.", "When: After every edit.",
        "Usage: prd alpha [--json] <folder> | prd alpha --list", "Arguments:", "- folder: The folder to check.",
        "- --json: Prints one JSON document — for a program.", "Exit codes:", "- 0: Clean.",
        "- 1: At least one finding. Fix each one.", "Outputs:",
        "- finding: One problem, as `<file>:<line>`, and what is wrong.", "Subcommands:",
        "- alpha run: Runs the check once.",
    ]
    assert run_2.stdout_lines == [
        "alpha run (inspect)", "What: Runs the check once.", "When: Before a commit.",
        "Usage: prd alpha run <folder>",
    ]
    assert run_3.stdout_lines == [
        "beta (change)", "What: Changes a folder.", "When: To change it.", "Usage: prd beta <id>",
        "Details:", "- mode: How it runs, where <x> is literal.",
    ]
    assert run_4.stdout_lines == [
        "inner (internal)", "What: A piece nobody types.", "Details:", "- reads: What it reads.",
    ]


def test_command_in_the_shipped_catalogue(tmp_path):
    """@prd T-034.5"""
    run_1 = run(["--command", "error"], tmp_path)  # PRD_HELP_DIR unset: the shipped catalogue
    run_2 = run(["--json", "--command", "error"], tmp_path)
    for r in (run_1, run_2):
        assert r.exit == 0, r.stderr
        assert r.stderr == ""
    lines = run_1.stdout_lines
    assert len(lines) >= 2, run_1.stdout
    assert lines[0] == "error (errors)"
    assert lines[1].startswith("What: "), lines[1]

    assert "Subcommands:" in lines, run_1.stdout
    after = lines[lines.index("Subcommands:") + 1:]
    commands = json_doc(run_2)["commands"]
    assert isinstance(commands, list) and commands, commands
    assert after == [f"- {c['command']}: {c['what']}" for c in commands[1:]]
    assert any(line.startswith("- error resolve: ") for line in after), after
