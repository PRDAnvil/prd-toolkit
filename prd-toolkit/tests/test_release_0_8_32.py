"""Pins for the 0.8.32 release, briefs for the person who asked for a change (FR-353 to FR-367), and the changes
merged since 0.8.31 (the errors, judge and deploy adoptions, E-126, E-131, E-138, E-139): the version and the changelog entry."""
import json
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
    assert plugin["version"] == "0.8.32"
    d = plugin["description"]
    market = json.loads((REPO / ".claude-plugin/marketplace.json").read_text())
    assert [(p["version"], p["description"]) for p in market["plugins"] if p["name"] == "prd-toolkit"] == [
        ("0.8.32", d)]
    assert (REPO / ".prd-toolkit/VERSION").read_text().strip() == "0.8.32"
    assert "Version 0.8.32." in flat(README[:README.index("\n## ")])
    assert "`/prd-toolkit:prd-brief` writes a brief" in flat(README[:README.index("\n## ")])


def test_the_plugin_holds_what_it_held():
    skills = sorted(p.parent.name for p in (ROOT / "skills").glob("*/SKILL.md"))
    commands = sorted(p.stem for p in (ROOT / "commands").glob("*.md"))
    assert len(skills) == 12 and len(commands) == 13  # briefs: prd-brief (AC-281.1), briefing-requesters
    assert "briefing-requesters" in skills and "prd-brief" in commands


def test_brief_is_plugin_only():
    assert (ROOT / "scripts/prd_brief.py").is_file()
    assert not (REPO / ".prd-toolkit/prd_brief.py").exists()
    for name in ("prdlint/brief.py", "prdlint/rules/briefs.py", "packs/service/brief.md"):
        assert (REPO / ".prd-toolkit" / name).is_file(), name


def test_changelog_entry():
    e = entry("0.8.32", "0.8.31")
    for needle in ("(FR-353 to FR-367)", "`/prd-toolkit:prd-brief <area | CS-nnn> --for <requester>`",
                   "`briefing-requesters`", "`docs/prd/<slug>/briefs/<scope>.md`", "`prd brief scope`",
                   "`prd brief check`", "`prd brief render`", "`prd brief collect`", "unanchored",
                   "Claude never sends it", "on the owner's yes", "runs from the plugin only",
                   "`brief-front-matter`", "`brief-sections`", "`brief-id-unknown`", "`brief-claim-unmarked`",
                   "`brief-figure`", "`brief-question`", "`brief-pack-block`", "48 rules",
                   "`brief: {guide: <file>, render: <command>}`", "E-126, E-131", "(E-138)", "(E-133 to E-137)", "errors, judge and deploy areas", "(E-139)", "24.0.0",
                   "**Upgrade:**", "`prdlint/brief.py`", "`prdlint/rules/briefs.py`", "`packs/service/brief.md`",
                   "A PRD needs no change", '`toolkit: ">=0.8.32,<0.9"`'):
        assert needle in e, needle
    assert "/Users/" not in e and "/private/" not in e and "docs/superpowers" not in e and "~/" not in e
    assert "AIT-" not in e and "Acuantia" not in e and "Looker" not in e
