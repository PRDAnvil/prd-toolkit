"""Pins for the 0.8.32 release, the One test argument column of the Levels table (E-139, #118), and the changes merged
since 0.8.31 (the errors, judge and deploy adoptions; E-126, E-131, E-138): the version and the changelog entry."""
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
    assert len(skills) == 12 and len(commands) == 13  # briefs: prd-brief (AC-281.1), briefing-requesters


def test_changelog_entry():
    e = entry("0.8.32", "0.8.31")
    for needle in ("(E-139, #118)", "`One test argument`", "`name`", "`path`", "`DataConvertTests`",
                   "is not path or name", "E-126, E-131, E-138", "20.4.0", "The lint rule count stays 41",
                   "**Upgrade:**", "`prdlint/errorreplay.py`", "`prdlint/model.py`", "`prdlint/rules/registries.py`",
                   "`help/commands.yaml`", "A PRD needs no change"):
        assert needle in e, needle
    assert "/Users/" not in e and "/private/" not in e and "docs/superpowers" not in e and "~/" not in e
    assert "AIT-" not in e
