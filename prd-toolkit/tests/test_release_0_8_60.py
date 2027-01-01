"""Pins for the 0.8.60 release, a PRD can say which languages it is built in (FR-568 to FR-581; #219): the version and
the changelog entry."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).parent.parent
REPO = ROOT.parent
README = (ROOT / "README.md").read_text(encoding="utf-8")
CHANGELOG = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")


def flat(s: str) -> str:
    return " ".join(s.split())


def entry(version: str, before: str) -> str:
    c = CHANGELOG
    return flat(c[c.index(f"- **{version}:**"):c.index(f"- **{before}:**")])


def test_versions():
    plugin = json.loads((ROOT / ".claude-plugin/plugin.json").read_text())
    assert re.fullmatch(r"\d+\.\d+\.\d+", plugin["version"])  # the current release is pinned in the newest test_release_*.py
    d = plugin["description"]
    market = json.loads((REPO / ".claude-plugin/marketplace.json").read_text())
    assert [(p["version"], p["description"]) for p in market["plugins"] if p["name"] == "prd-toolkit"] == [
        (plugin["version"], d)]
    assert (REPO / ".prd-toolkit/VERSION").read_text().strip() == plugin["version"]
    assert f"Version {plugin['version']}." in flat(README[:README.index("\n## ")])


def test_the_plugin_holds_what_it_held():
    skills = sorted(p.parent.name for p in (ROOT / "skills").glob("*/SKILL.md"))
    commands = sorted(p.stem for p in (ROOT / "commands").glob("*.md"))
    assert len(skills) >= 12 and len(commands) >= 13


def test_the_readme_says_what_stacks_are():
    intro = flat(README[:README.index("\n## ")])  # what they are not yet is pinned in the newest test_release_*.py
    for needle in ("`stacks/<stack>.md`", "`format: 3`"):
        assert needle in intro, needle


def test_changelog_entry():
    e = entry("0.8.60", "0.8.59")
    for needle in ("(FR-568 to FR-581, FR-223, FR-305; #219)", "`stacks/<stack>.md`", "`format: 3`",
                   "`- Main stack: <stack>`", "`## Profile`", "`## Deliverables`", "`## Areas`", "`## Built`",
                   "`## Variants`", "behind", "`releasable`", "`prd status`", "`--stack <stack>`",
                   "`prd context --area <area> --stack <stack>`", "`changing-prds`", "`references/prd-format.md`",
                   "do not read stacks yet", "an exception to the feature freeze that the owner granted",
                   "55.0.1", "is 50", "**Upgrade:**", "from the 0.8.60 plugin", "commit `.prd-toolkit/`",
                   "`prdlint/stacks.py`", "`prdlint/rules/stacks.py`", "A PRD needs no change",
                   "is read exactly as before"):
        assert needle in e, needle
    assert "/Users/" not in e and "/private/" not in e and "docs/superpowers" not in e and "~/" not in e
    assert "AIT-" not in e and "Acuantia" not in e and "Looker" not in e and "Incise" not in e
