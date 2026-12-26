"""Pins for the 0.8.56 release, an adoption item shows the session's recommendation (FR-566; #207): the version and
the changelog entry."""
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
    e = entry("0.8.56", "0.8.55")
    for needle in ("(FR-566, FR-550, FR-553, FR-554, FR-555, FR-556, FR-557, FR-558, FR-559, FR-560; #207)",
                   "`prd confirm open` takes `--recommendations <file>`", "`decision`, `text` and `reason`",
                   "`Use this` opens the matching answer with the text filled in and saves nothing",
                   "`Replace my words with this`", "A ★ in the list marks a requirement",
                   "never in the PRD", "`adopting-prds`", "uses no memory note", "48.1.0", "49",
                   "**Upgrade:**", "from the 0.8.56 plugin", "commit `.prd-toolkit/`", "`prd_confirm.py`",
                   "`prdlint/confirm.py`", "`confirm/panel.html`", "`help/commands.yaml`"):
        assert needle in e, needle
    assert "/Users/" not in e and "/private/" not in e and "docs/superpowers" not in e and "~/" not in e
    assert "AIT-" not in e and "Acuantia" not in e and "Looker" not in e and "Incise" not in e
