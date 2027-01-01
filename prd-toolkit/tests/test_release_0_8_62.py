"""Pins for the 0.8.62 release, a language's practices, tools and CI jobs before its first build (FR-597 to FR-600;
#219): the version, the README's intro and the changelog entry."""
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
    assert plugin["version"] == "0.8.62"
    d = plugin["description"]
    market = json.loads((REPO / ".claude-plugin/marketplace.json").read_text())
    assert [(p["version"], p["description"]) for p in market["plugins"] if p["name"] == "prd-toolkit"] == [
        ("0.8.62", d)]
    assert (REPO / ".prd-toolkit/VERSION").read_text().strip() == "0.8.62"
    assert "Version 0.8.62." in flat(README[:README.index("\n## ")])


def test_the_plugin_holds_what_it_held():
    skills = sorted(p.parent.name for p in (ROOT / "skills").glob("*/SKILL.md"))
    commands = sorted(p.stem for p in (ROOT / "commands").glob("*.md"))
    assert len(skills) == 12 and len(commands) == 13


def test_the_readme_says_what_comes_before_a_stacks_first_code_and_what_is_not_there_yet():
    intro = flat(README[:README.index("\n## ")])
    for needle in ("`prd stacks tools`", "`prd stacks ready`", "`prd stacks test`", "before its first code",
                   "does not yet add a language to a PRD as one guided command, release or deploy a second stack"):
        assert needle in intro, needle


def test_changelog_entry():
    e = entry("0.8.62", "0.8.61")
    for needle in ("(FR-597 to FR-600, FR-048 to FR-051, FR-055, FR-589, FR-595; #219)", "`go version` 1.27 or later",
                   "`old:`", "`unknown:`", "`prd stacks ready <prd folder> <stack> --area <area>`", "`- Practices: none (<reason>)`", "`prd stacks test <prd folder> <stack> <level>`",
                   "`Stack` column", "`/prd-toolkit:prd-practices <stack>`", "`stack-test-root`", "E-222", "E-220",
                   "has built nothing yet; no test to run", "another area of that stack", "no `adoption.md`",
                   "Not yet there:", "one guided command", "errors in a second stack", "release and deploy of a second stack",
                   "an exception to the feature freeze that the owner granted", "70.1.0", "stays 50",
                   "**Upgrade:**", "from the 0.8.62 plugin", "commit `.prd-toolkit/`", "`prdlint/projectrun.py` is new",
                   "prd hooks ci --<forge> --force docs/prd/<slug>`", "has built nothing", "byte for byte"):
        assert needle in e, needle
    assert "/Users/" not in e and "/private/" not in e and "docs/superpowers" not in e and "~/" not in e
    assert "AIT-" not in e and "Acuantia" not in e and "Looker" not in e and "Incise" not in e
