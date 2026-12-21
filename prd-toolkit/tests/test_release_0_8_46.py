"""Pins for the 0.8.46 release, a README on the ID ledger (FR-562, FR-509, FR-512, FR-098): the version and the
changelog entry."""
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
    assert len(skills) == 12 and len(commands) == 13


def test_the_release_ships_the_ledger_readme_template():
    assert (ROOT / "templates/ledger-readme.md").is_file()
    assert (REPO / ".prd-toolkit/templates/ledger-readme.md").read_bytes() == (
        ROOT / "templates/ledger-readme.md").read_bytes()


def test_changelog_entry():
    e = entry("0.8.46", "0.8.45")
    for needle in ("(FR-562, FR-509, FR-512, FR-098)", "`prd-ids`", "`README.md`", "`templates/ledger-readme.md`",
                   "`<ID> <YYYY-MM-DD> seed|claim`", "`.ids`", "`prd_change.py`", "`prd hooks install`",
                   "`.prd-toolkit/templates/`", "42.0.0", "49", "**Upgrade:**", "from the 0.8.46 plugin",
                   "`prdlint/change.py`", "`prdlint/hooks.py`", "`help/commands.yaml`", "next claim"):
        assert needle in e, needle
    assert "/Users/" not in e and "/private/" not in e and "docs/superpowers" not in e and "~/" not in e
    assert "AIT-" not in e and "Acuantia" not in e and "Looker" not in e and "Incise" not in e
