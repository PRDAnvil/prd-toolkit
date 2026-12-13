"""Pins for the 0.8.41 release, error replay: a test correction (FR-508) and fixes to how a fix is proven (E-132, E-182,
E-185 to E-187, E-189, E-190): the version and the changelog entry."""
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
    e = entry("0.8.41", "0.8.40")
    for needle in ("(FR-508; E-132, E-182, E-185 to E-187, E-189, E-190)", "--test-correction",
                   "`<T-id> [<level>], PRD <X.Y.Z>, test corrected in <sha>`", "sixth form", "(FR-508, E-190)",
                   "`handling-errors`", "(E-132)", "(E-182)", "(E-185)", "(E-186)",
                   "`<E-id>: <T-id> known-failing fails on <sha>^: <file>`", "`\"known-failing\"`", "(E-187)",
                   "T-378.5", "30 s", "(E-189)", "33.0.0", "48", "**Upgrade:**", "`prd_error.py`",
                   "`prdlint/errorreplay.py`", "`prdlint/errors.py`", "`help/commands.yaml`", "`help/fields.yaml`",
                   "A PRD needs no change"):
        assert needle in e, needle
    assert "/Users/" not in e and "/private/" not in e and "docs/superpowers" not in e and "~/" not in e
    assert "AIT-" not in e and "Acuantia" not in e and "Looker" not in e and "Incise" not in e
