"""Pins for the 0.7.1 release text: versions and the changelog entry; the README's form part and its 0.7.1 limits moved to
the docs site (CS-001)."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).parent.parent
REPO = ROOT.parent
README = (ROOT / "README.md").read_text(encoding="utf-8")
CHANGELOG = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
SPEC_REL = "docs/superpowers/specs/2026-11-03-prd-toolkit-0.7.1-confirm-form-design.md"


def flat(s: str) -> str:
    return " ".join(s.split())


def test_versions():
    plugin = json.loads((ROOT / ".claude-plugin/plugin.json").read_text())
    assert re.fullmatch(r"\d+\.\d+\.\d+", plugin["version"])
    market = json.loads((REPO / ".claude-plugin/marketplace.json").read_text())
    assert [p["version"] for p in market["plugins"] if p["name"] == "prd-toolkit"] == [plugin["version"]]
    assert re.search(r"Version \d+\.\d+\.\d+\.", README)
    assert "(../docs/superpowers/specs/)" in README and (REPO / SPEC_REL).is_file()


def test_changelog_entry():
    c = CHANGELOG
    assert c.index("- **0.7.1:**") < c.index("- **0.7.0:**")
    e = flat(c[c.index("- **0.7.1:**"):c.index("- **0.7.0:**")])
    for needle in ("prd_confirm.py", "form.html", "prd_hooks.py install", "No PRD needs an edit"):
        assert needle in e, needle
