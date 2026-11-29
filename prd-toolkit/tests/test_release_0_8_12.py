"""Pins for the 0.8.12 release: the version, the commands table and the changelog entry; the README's pack-writing
section and its parts on the cards' area and URL moved to the docs site (CS-001)."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).parent.parent
REPO = ROOT.parent
README = (ROOT / "README.md").read_text(encoding="utf-8")
CHANGELOG = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")


def flat(s: str) -> str:
    return " ".join(s.split())


def section(title: str) -> str:
    a = README.index(f"\n## {title}\n")
    return README[a:README.index("\n## ", a + 1)]


def test_versions():
    plugin = json.loads((ROOT / ".claude-plugin/plugin.json").read_text())
    assert re.fullmatch(r"\d+\.\d+\.\d+", plugin["version"])  # the current release is pinned in the newest test_release_*.py
    d = plugin["description"]
    assert "a pack written from two adopted PRDs" in d and "/prd-toolkit:prd-pack" in d
    assert "best-practice sources" in d and "/prd-toolkit:prd-practices" in d and "a 41-rule linter" in d
    market = json.loads((REPO / ".claude-plugin/marketplace.json").read_text())
    assert [(p["version"], p["description"]) for p in market["plugins"] if p["name"] == "prd-toolkit"] == [
        (plugin["version"], d)]
    assert (REPO / ".prd-toolkit/VERSION").read_text().strip() == plugin["version"]
    assert f"Version {plugin['version']}." in README
    assert "design spec, `docs/superpowers/specs/2026-11-15-prd-toolkit-0.8.12-pack-authoring-design.md`" in CHANGELOG


def test_readme_counts_what_the_plugin_holds():
    skills = sorted(p.parent.name for p in (ROOT / "skills").glob("*/SKILL.md"))
    commands = sorted(p.stem for p in (ROOT / "commands").glob("*.md"))
    assert len(skills) >= 11 and "authoring-packs" in skills  # the current count is pinned in the newest test_release_*.py
    assert len(commands) >= 12 and "prd-pack" in commands
    table = section("Commands and skills")
    assert "| `/prd-toolkit:prd-pack <PRD folder A> <PRD folder B> [<pack name>]` | `prd-toolkit:authoring-packs` |" in table
    for name in commands:
        assert f"`/prd-toolkit:{name}" in table, name


def test_changelog_entry():
    c = CHANGELOG
    e = flat(c[c.index("- **0.8.12:**"):c.index("- **0.8.11:**")])
    for needle in ("`authoring-packs`", "/prd-toolkit:prd-pack", "`prd_pack.py`", "prd pack compare", "prd pack check",
                   "--lift", "--url", "prd error url", "`URL:`", "`Target:`", "`areas`", "`url`",
                   "7.3.0", "7.1.0", "pack-authoring", "card-context", "standards-run",
                   "E-025", "E-026", "E-027",
                   "**Upgrade:**", "hooks install docs/prd/<slug>", "hooks ci --github --force docs/prd/<slug>",
                   "**Known limits:**", "E-028", "E-029", "needs judgment", "ordinary words",
                   "**Evals and proof:**", "29 cases", "26 score 1.00", "two static web sites"):
        assert needle in e, needle
    assert "/Users/" not in e


def test_the_priority_plan_marks_it_delivered():
    plan = (REPO / "docs/superpowers/plans/2026-11-14-prd-toolkit-engine-ports.md").read_text(encoding="utf-8")
    row = next(l for l in plan.splitlines() if l.startswith("| 6 | **0.8.12** |"))
    assert "delivered" in row and "| done |" in row
