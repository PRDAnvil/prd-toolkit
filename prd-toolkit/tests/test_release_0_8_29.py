"""Pins for the 0.8.29 release, the trace fix (E-111) and the fixes merged since 0.8.28 (E-053 to E-072):
the version and the changelog entry."""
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
    e = entry("0.8.29", "0.8.28")
    for needle in ("(E-111)", "`prd error resolve docs/prd/<slug> <E-nnn> --trace --commit <sha> --version <X.Y.Z>`",
                   "`trace, PRD <X.Y.Z>, fixed in <sha>`", "five forms", "`test-cites-live`",
                   "(E-053)", "(E-055)", "(E-065)", "(E-066)", "(E-067)", "(E-069)", "(E-070)", "(E-071)", "(E-072)", "`prd_block.py`", "`prdlint/overview.py`", "17.0.0",
                   "The lint rule count stays 41", "**Upgrade:**", "`help.yaml`", "`prdlint/errorreplay.py`",
                   "A PRD needs no change"):
        assert needle in e, needle
    assert "/Users/" not in e and "/private/" not in e and "docs/superpowers" not in e and "~/" not in e
    assert "AIT-" not in e
