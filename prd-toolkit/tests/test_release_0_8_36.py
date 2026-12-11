"""Pins for the 0.8.36 release, the fixes to the tester guard (E-115, E-116, E-117, E-127, E-184), the error ledger
(E-121 to E-125), the published page (E-158 to E-165) and adoption (E-167, E-181): the version and the changelog
entry."""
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


def test_changelog_entry():
    e = entry("0.8.36", "0.8.35")
    for needle in ("(E-127; E-184", "`<session id>/tasks/<id>.output`", "`2>&1` (E-115)", "(E-116)", "(E-117)",
                   "(E-121)", "(E-122)", "(E-125)", "(E-123)", "`prd_error: --evidence-file <file>: cannot be read`",
                   "(E-158)", "(E-159)", "(E-160)", "(E-161)", "(E-162, E-163)", "(E-164)",
                   "`(uncommitted changes)`", "(E-181)", "(E-167)", "29.0.0", "48", "**Upgrade:**",
                   "`prd_error.py`", "`prdlint/errors.py`", "`prdlint/publish.py`", "`help/commands.yaml`",
                   "`languages/en.yaml`", "`languages/es.yaml`", "A PRD needs no change"):
        assert needle in e, needle
    assert "/Users/" not in e and "/private/" not in e and "docs/superpowers" not in e and "~/" not in e
    assert "AIT-" not in e and "Acuantia" not in e and "Looker" not in e
