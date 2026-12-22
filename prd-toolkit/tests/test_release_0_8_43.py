"""Pins for the 0.8.43 release, format 2: IDs claimed on an ID ledger and the version written at landing (FR-509 to
FR-519; E-195 to E-199, E-202 to E-204): the version and the changelog entry."""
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
    head = flat(README[:README.index("\n## ")])
    assert f"Version {plugin['version']}." in head
    assert "`format: 2`" in head and "ID ledger" in head


def test_the_plugin_holds_what_it_held():
    skills = sorted(p.parent.name for p in (ROOT / "skills").glob("*/SKILL.md"))
    commands = sorted(p.stem for p in (ROOT / "commands").glob("*.md"))
    assert len(skills) == 12 and len(commands) == 13


def test_changelog_entry():
    e = entry("0.8.43", "0.8.42")
    for needle in ("(FR-509 to FR-519; E-195 to E-199, E-202 to E-204)", "`format: 2`", "`prd-ids`",
                   "`prd change ids claim <prd> <kinds…>`", "`ids next`", "`<ID> <YYYY-MM-DD> claim`",
                   "`prd-toolkit <prd-toolkit@invalid>`", "`PRD_IDS_IDENTITY`", "`id-claimed`", "`prd error new`",
                   "CH-nnn", "`prd change land <prd>`", "`docs(prd): land", "`prd change check <prd> <base>..<head>`",
                   "`prd-check`", "`prd change migrate <prd>`", "`(removed in CH-nnn)`", "`prd error resolve --version`",
                   "CS-nnn", "production run waits", "A format-1 PRD works as before", "below 3.15", "(E-202)",
                   "40.0.1", "49", "**Upgrade:**", "from the 0.8.43 plugin", "`prdlint/change.py`",
                   "`prd hooks ci --<forge> --force docs/prd/<slug>`"):
        assert needle in e, needle
    for skill in ("changing-prds", "building-from-prds", "coordinating-prds", "handling-errors",
                  "deploying-from-prds", "briefing-requesters"):
        assert f"`{skill}`" in e, skill
    assert "/Users/" not in e and "/private/" not in e and "docs/superpowers" not in e and "~/" not in e
    assert "AIT-" not in e and "Acuantia" not in e and "Looker" not in e and "Incise" not in e
