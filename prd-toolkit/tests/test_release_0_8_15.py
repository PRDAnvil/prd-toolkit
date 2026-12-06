"""Pins for the 0.8.15 release, an error class settled on a run: the version and the changelog entry; the README
sections for the explanation, the sixth class, `reopen` and the card's question answer moved to the docs site
(CS-001)."""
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
    assert "a class settled on a run and taken back when a run shows it wrong" in d and "a 48-rule linter" in d
    market = json.loads((REPO / ".claude-plugin/marketplace.json").read_text())
    assert [(p["version"], p["description"]) for p in market["plugins"] if p["name"] == "prd-toolkit"] == [
        (plugin["version"], d)]
    assert (REPO / ".prd-toolkit/VERSION").read_text().strip() == plugin["version"]
    intro = flat(README[:README.index("\n## ")])
    assert f"Version {plugin['version']}." in intro and "`prd error reopen`" in intro


def test_the_plugin_holds_what_it_held():
    skills = sorted(p.parent.name for p in (ROOT / "skills").glob("*/SKILL.md"))
    commands = sorted(p.stem for p in (ROOT / "commands").glob("*.md"))
    assert len(skills) == 12 and len(commands) == 13  # briefs: prd-brief (AC-281.1), briefing-requesters


def test_changelog_entry():
    e = entry("0.8.15", "0.8.14")
    for needle in ("`prd error reopen`", "`--explanation`", "`--class unclassified`", "`not a defect`",
                   "Ask a question", "`prd gates wait`", "`Reopened:`", "10.0.0", "`error-reopen`",
                   "FR-251", "FR-253", "FR-254", "AC-026.2", "AC-145.1", "AC-146.4", "AC-067.3",
                   "The lint rule count stays 41", "`adopting-prds`",
                   "**Upgrade:**", "hooks install docs/prd/<slug>", "from the 0.8.15 plugin", "commit `.prd-toolkit/`",
                   "The generated CI file is unchanged", "a PRD needs no change",
                   "**Evals:**", "`error-reproduce-before-propose`", "`error-unsure-reply-not-confirmed`",
                   "`error-reverify-before-fix`", "evals/BASELINE.md"):
        assert needle in e, needle
    assert "/Users/" not in e and "/private/" not in e and "docs/superpowers" not in e
