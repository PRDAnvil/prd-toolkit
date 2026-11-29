"""Pins for the 0.8.2 release text: versions, the changelog and the three wording fixes; the README's inbox part and its
0.8.2 limits moved to the docs site (CS-001)."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).parent.parent
REPO = ROOT.parent
README = (ROOT / "README.md").read_text(encoding="utf-8")
CHANGELOG = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
FORMAT = (ROOT / "references/prd-format.md").read_text(encoding="utf-8")
CHANGE_SET = (ROOT / "skills/coordinating-prds/running-a-change-set.md").read_text(encoding="utf-8")
TESTER = (ROOT / "agents/prd-tester.md").read_text(encoding="utf-8")
SPEC_REL = "docs/superpowers/specs/2026-11-04-prd-toolkit-0.8.2-decision-inbox-design.md"


def flat(s: str) -> str:
    return " ".join(s.split())


def entry() -> str:
    c = CHANGELOG
    return flat(c[c.index("- **0.8.2:**"):c.index("- **0.8.1:**")])


def test_versions():
    plugin = json.loads((ROOT / ".claude-plugin/plugin.json").read_text())
    assert re.fullmatch(r"\d+\.\d+\.\d+", plugin["version"])  # the current release is pinned in the newest test_release_*.py
    market = json.loads((REPO / ".claude-plugin/marketplace.json").read_text())
    assert [p["version"] for p in market["plugins"] if p["name"] == "prd-toolkit"] == [plugin["version"]]
    assert re.search(r"Version \d+\.\d+\.\d+\.", README)
    assert f"`{SPEC_REL}`" in CHANGELOG


def test_changelog_entry():
    c = CHANGELOG
    assert c.index("- **0.8.2:**") < c.index("- **0.8.1:**")
    e = entry()
    for needle in (
        "prd_gates.py serve", "prd_gates.py wait", "`by`", "(form)", "`.prd-toolkit/gates/inbox.html`",
        "`/ping`", "Keep it as it is", "Change it…", "Answer in my own words",      # section 13
        "`--touches -`", "`Touches: -`", "E-012 follows E-010",
        "`<id>.output`", "`.prd-toolkit/packs/`",                                  # section 14
        "`prd_build_check.py --stale`", "`Rewrite:`",                              # section 15
        "`symptom:`", "names no symptom",                                          # section 16
        "`prd_deploy.py record`", "`prd_block.py`", "round branch", "`--tb=short`",  # section 17
        "verified with no build-gate test", "`prd-round/<area>-<n>`",
        "retargeting an area is a conversion, which a later prd-toolkit release brings",
        "the 0.8.1 interface", "approval gate", "`done`", "`prd_confirm.py open`",
    ):
        assert needle in e, needle
    assert "re-run `prd_hooks.py install`" in e and "Re-run `prd_block.py`" in e


def test_format_deployed_names_record():
    i = FORMAT.index("`## Deployed` is the PRD's record")
    a = flat(FORMAT[i:FORMAT.index("**Migration from 0.4.**", i)])
    for needle in ("`prd_deploy.py record <prd dir>", "deploy the owner did by hand", "moves no status", "never writes that row directly"):
        assert needle in a, needle


def test_change_set_names_the_round_branch():
    t = flat(CHANGE_SET)
    assert "builder's worktree" not in t
    assert "`prd-round/<area>-<n>` branch" in t and "in the session's own worktree" in t


def test_tester_description_matches_the_round_branch_build():
    d = TESTER.split("\n", 4)[2]
    assert d.startswith("description:")
    assert "built elsewhere" not in d
    assert "while the builder's round runs on its own branch" in d


def test_the_changelog_links_the_spec_its_sections_name():
    e = entry()
    assert "(section 13)" in e
    assert f"design spec, `{SPEC_REL}`" in e
    assert e.index(f"design spec, `{SPEC_REL}`") < e.index("(section 13)")


def test_the_tester_rewrite_scaffold_header_says_what_it_builds():
    header = (ROOT / "evals/tester-rewrite-only-that-test/scaffold.sh").read_text(encoding="utf-8").splitlines()[1]
    assert "one note stored first" in header and "corrects T-001.1's expected id from 1 to 2" in header
    assert "corrects T-001.1's test case input" not in header


def test_the_0_8_2_baseline_says_no_stale_uncommitted_and_keeps_each_table_whole():
    text = (ROOT / "evals/BASELINE.md").read_text(encoding="utf-8")
    part = text[:text.index("### Rounds and rulings (0.8.1)")]  # the 0.8.2 tasks' records
    assert "(uncommitted)" not in part
    lines = part.split("\n")
    split = [n + 1 for n in range(1, len(lines) - 1) if lines[n] == "" and lines[n - 1].startswith("|") and lines[n + 1].startswith("|")]
    assert split == []
