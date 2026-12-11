"""Pins for the 0.8.36 release, fixes in links (E-141, E-142, E-145, E-147), errors (E-121 to E-125), publish
(E-158 to E-165), the tester guard (E-115, E-116, E-117, E-127) and adoption (E-179, E-181): the version and the
changelog entry."""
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
    assert plugin["version"] == "0.8.36"
    d = plugin["description"]
    market = json.loads((REPO / ".claude-plugin/marketplace.json").read_text())
    assert [(p["version"], p["description"]) for p in market["plugins"] if p["name"] == "prd-toolkit"] == [
        ("0.8.36", d)]
    assert (REPO / ".prd-toolkit/VERSION").read_text().strip() == "0.8.36"
    assert "Version 0.8.36." in flat(README[:README.index("\n## ")])


def test_the_plugin_holds_what_it_held():
    skills = sorted(p.parent.name for p in (ROOT / "skills").glob("*/SKILL.md"))
    commands = sorted(p.stem for p in (ROOT / "commands").glob("*.md"))
    assert len(skills) == 12 and len(commands) == 13


def test_changelog_entry():
    e = entry("0.8.36", "0.8.35")
    for needle in ("(E-141)", "(E-142)", "(E-145)", "(E-147)", "`links-format`", "`change-sets`",
                   "`PRD_LINKS_TIMEOUT`", "(E-121)", "(E-122)", "(E-123)", "(E-124)", "(E-125)",
                   "`prd error check`", "`prd error resolve --t`", "`prd error new`",
                   "(E-158)", "(E-159)", "(E-160)", "(E-161)", "(E-162)", "(E-163)", "(E-164)", "(E-165)",
                   "`(uncommitted changes)`", "(E-115)", "(E-116)", "(E-117)", "(E-127)", "`2>&1`",
                   "`adopting-prds`", "(E-179)", "(E-181)", "28.0.1", "48",
                   "**Upgrade:**", "`prdlint/rules/links.py`", "`prdlint/publish.py`", "A PRD needs no change"):
        assert needle in e, needle
    assert "/Users/" not in e and "/private/" not in e and "docs/superpowers" not in e and "~/" not in e
    assert "AIT-" not in e and "Acuantia" not in e and "Looker" not in e
