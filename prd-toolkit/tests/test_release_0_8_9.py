"""Pins for the 0.8.9 release: the version and the changelog entry; the README's Help section moved to the docs site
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


def test_versions():
    plugin = json.loads((ROOT / ".claude-plugin/plugin.json").read_text())
    assert re.fullmatch(r"\d+\.\d+\.\d+", plugin["version"])  # the current release is pinned in the newest test_release_*.py
    assert "a help catalogue" in plugin["description"]
    market = json.loads((REPO / ".claude-plugin/marketplace.json").read_text())
    assert [(p["version"], p["description"]) for p in market["plugins"] if p["name"] == "prd-toolkit"] == [
        (plugin["version"], plugin["description"])]
    assert (REPO / ".prd-toolkit/VERSION").read_text().strip() == plugin["version"]
    assert f"Version {plugin['version']}." in README


def test_changelog_entry():
    c = CHANGELOG
    e = flat(c[c.index("- **0.8.9:**"):c.index("- **0.8.8:**")])
    for needle in ("prd help", "--json", "--key", "--rule", "PRD_HELP_FILE", "6.3.0", "**Upgrade:**",
                   "hooks install docs/prd/<slug>", "**Evals:**", "not rerun"):
        assert needle in e, needle


def test_the_priority_plan_marks_it_delivered():
    plan = (REPO / "docs/superpowers/plans/2026-11-14-prd-toolkit-engine-ports.md").read_text(encoding="utf-8")
    row = next(l for l in plan.splitlines() if l.startswith("| 3 | **0.8.9** |"))
    assert "| done |" in row
