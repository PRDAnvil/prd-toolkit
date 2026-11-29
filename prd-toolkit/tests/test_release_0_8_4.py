"""Pins for the 0.8.4 release text: versions and the changelog entry; the README's part on the PRD READMEs and the
Overview tab, its testing guide and its 0.8.4 limits moved to the docs site (CS-001)."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).parent.parent
REPO = ROOT.parent
README = (ROOT / "README.md").read_text(encoding="utf-8")
CHANGELOG = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
SPEC_REL = "docs/superpowers/specs/2026-11-04-prd-toolkit-0.8.4-prd-readmes-design.md"


def flat(s: str) -> str:
    return " ".join(s.split())


def entry() -> str:
    c = CHANGELOG
    assert c.index("- **0.8.4:**") < c.index("- **0.8.3:**")
    return flat(c[c.index("- **0.8.4:**"):c.index("- **0.8.3:**")])


def test_versions():
    plugin = json.loads((ROOT / ".claude-plugin/plugin.json").read_text())
    assert re.fullmatch(r"\d+\.\d+\.\d+", plugin["version"])  # the current release is pinned in the newest test_release_*.py
    market = json.loads((REPO / ".claude-plugin/marketplace.json").read_text())
    assert [p["version"] for p in market["plugins"] if p["name"] == "prd-toolkit"] == [plugin["version"]]
    assert re.search(r"Version \d+\.\d+\.\d+\.", README)
    assert f"`{SPEC_REL}`" in CHANGELOG and (REPO / SPEC_REL).is_file()
    assert (REPO / ".prd-toolkit/VERSION").read_text().strip() == plugin["version"]


def test_changelog_entry():
    e = entry()
    assert f"design spec, `{SPEC_REL}`" in e
    for needle in (
        "docs/prd/README.md", "docs/prd/<slug>/README.md", "Overview", "Principles:", "Getting started:",
        "`check --ci`", "stale", "hand-edited", "two branches", "FR-015", "5.1.0",
        # the ten fixes of spec section 16
        "`symptom:` line",                                   # 1
        "`--directory <d>`",                                     # 2
        "checked `grep`", "`--include`", "`--exclude`", "before the pattern",  # 3
        "--literal-pathspecs",                         # 4
        "base or the working tree",                          # 5
        "executable bit", "timed out after",                 # 6
        "`deploy-step:<run id>:unreadable`",                 # 7
        "`gates`", "`change`", "`judge`", "`packs`", "`not started`",  # 8
        "first non-blank stdout line",                       # 9
        "PR #18", "5.0.0", "first ships to installs in 0.8.4",  # 10
    ):
        assert needle in e, needle
    assert "The fixes from the 0.8.2 proof" in flat(CHANGELOG)  # the 0.8.3 entry stays
    assert "a directory or broken link named `<name>.yaml`" in flat(CHANGELOG)
