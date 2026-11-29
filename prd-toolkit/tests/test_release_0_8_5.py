"""Pins for the 0.8.5 release text: versions, the upgrade note and the changelog entry; the README's parts for each item
and its 0.8.5 limits moved to the docs site (CS-001)."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).parent.parent
REPO = ROOT.parent
README = (ROOT / "README.md").read_text(encoding="utf-8")
CHANGELOG = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
SPEC_REL = "docs/superpowers/specs/2026-11-08-prd-toolkit-0.8.5-design.md"
SPEC84_REL = "docs/superpowers/specs/2026-11-04-prd-toolkit-0.8.4-prd-readmes-design.md"


def flat(s: str) -> str:
    return " ".join(s.split())


def entry(ver: str, nxt: str) -> str:
    c = CHANGELOG
    return flat(c[c.index(f"- **{ver}:**"):c.index(f"- **{nxt}:**")])


def test_versions():
    plugin = json.loads((ROOT / ".claude-plugin/plugin.json").read_text())
    assert re.fullmatch(r"\d+\.\d+\.\d+", plugin["version"])  # the current release is pinned in the newest test_release_*.py
    market = json.loads((REPO / ".claude-plugin/marketplace.json").read_text())
    assert [p["version"] for p in market["plugins"] if p["name"] == "prd-toolkit"] == [plugin["version"]]
    assert re.search(r"Version \d+\.\d+\.\d+\.", README)
    assert f"`{SPEC_REL}`" in CHANGELOG and (REPO / SPEC_REL).is_file()
    assert (REPO / ".prd-toolkit/VERSION").read_text().strip() == plugin["version"]


def test_changelog_entry():
    c = CHANGELOG
    assert c.index("- **0.8.5:**") < c.index("- **0.8.4:**")
    e = entry("0.8.5", "0.8.4")
    assert f"design spec, `{SPEC_REL}`" in e
    for needle in (
        "prd_deploy.py confirm", "`--step N --reply TEXT`",                      # 1
        "`prd_error.py new`", "uncommitted",                         # 2
        "`Timeout`", "`--timeout`",                                  # 3
        "`Branch`", "the close is on",                               # 4
        "matches `<pattern>`",                                                 # 5
        "`prd_change.py pack`", "no dry run (pack version only)",    # 6
        "`MOVED: line", "pulled in; not counted",                    # 7
        "--sources <file>",                                               # 8
        "inline SVG", "mermaidx==0.11.3", "diagram at <file>:<line> shown as source",  # 9
        "`--pyargs`", "unquoted glob",                               # 10
        "pytest-xdist", "-n auto",                                   # 11
        "Item A", "Item B",
        "6.0.0", "5.2.0", "FR-016", "FR-017", "FR-018", "FR-010",
        "FR-016 (lint reports a `testing.md` Levels `Timeout` cell that is not a whole number of seconds of at least 1: `runbook-tests`)",
        "FR-017 (an `operations.md` Environments `Branch` cell that `git check-ref-format --branch` refuses: `runbook-env`)",
        "FR-018 (a runbook Check whose `matches` pattern does not compile or that holds both `prints` and `matches`: `runbook-steps`)",
        "Upgrading from 0.8.4",
        "re-run `prd_hooks.py install docs/prd/<slug>`", "no PRD changes", "ends with `prd_change.py pack`",
    ):
        assert needle in e, needle


def test_084_entry_holds_the_live_proof():
    e = entry("0.8.4", "0.8.3")
    assert "Proven live after the merge on 2026-11-08" in e
    assert "five checked greps with no refusal" in e and "`uv run --directory`" in e
    assert "drawing it is 0.8.5's item 9" not in e
