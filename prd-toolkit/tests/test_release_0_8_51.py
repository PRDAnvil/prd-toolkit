"""Pins for the 0.8.51 release, prd error check judges each deploy run against the runbook it ran, and a by-hand
record resolves no entry (FR-351, FR-347; E-213): the version and the changelog entry."""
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
    e = entry("0.8.51", "0.8.50")
    for needle in ("(FR-351, FR-347; E-213, #202)", "`prd error check`", "the runbook it ran",
                   "`did not finish <environment>`", "`Detected:`", "`head`", "`runbook` digest",
                   "A log with neither field is judged at the range's head",
                   "`no commit in the history of HEAD holds the runbook run <id> ran`", "`by` `hand`",
                   "`prd error resolve --run`", "`run <run id> is a by-hand record, which resolves no entry`",
                   "45.0.0", "49", "**Upgrade:**", "from the 0.8.51 plugin", "commit `.prd-toolkit/`",
                   "its `VERSION` and `prdlint/errors.py` change", "A PRD needs no change."):
        assert needle in e, needle
    assert "/Users/" not in e and "/private/" not in e and "docs/superpowers" not in e and "~/" not in e
    assert "AIT-" not in e and "Acuantia" not in e and "Looker" not in e and "Incise" not in e
