"""Pins for the 0.8.61 release, an area can be built and tested in a second language (FR-582 to FR-596, FR-288, FR-114;
#219): the version, the README's intro and the changelog entry."""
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
    assert len(skills) >= 12 and len(commands) >= 13


def test_the_readme_says_what_a_second_stack_gets():
    intro = flat(README[:README.index("\n## ")])  # what is not there yet is pinned in the newest test_release_*.py
    for needle in ("An area can be built and tested in a second stack", "`/prd-toolkit:prd-build <area> --stack <stack>`",
                   "`prd stacks`"):
        assert needle in intro, needle
    assert "does not yet build" not in intro


def test_changelog_entry():
    e = entry("0.8.61", "0.8.60")
    for needle in ("(FR-582 to FR-596, FR-288, FR-114; #219)", "`/prd-toolkit:prd-build <area> [IDs] --stack <stack>`",
                   "`## Levels`", "`Tools`", "`Subject`", "`Build`", "`Test roots`", "`Runner setup`", "`stacks:`",
                   "`prd stacks`", "`tools`", "`behind`", "`cases`", "`record`", "`digest`", "`prd context --stack <stack>`",
                   "`prd build-check --diff --stack <stack> --area <area>`", "tester guard", "`stack-boundary`",
                   "`test-<stack>-<level>`", "`standards-<n>`", "no `Status:` line", "Built rows",
                   "`building-from-prds`", "`testing-from-prds`",
                   "Not yet there:", "errors in a second stack", "`--fixes`", "release and deploy of a second stack",
                   "adding a language", "only once a file of that stack exists", "is not yet per stack",
                   "build a new stack in the pull request that adds it", "the longest harness command",
                   "an exception to the feature freeze that the owner granted", "64.0.0", "stays 50",
                   "**Upgrade:**", "from the 0.8.61 plugin", "commit `.prd-toolkit/`", "`prd_stacks.py` is new",
                   "`prd_build_check.py`", "`prd_dispatch.py`", "A PRD needs no change", "byte for byte"):
        assert needle in e, needle
    assert "/Users/" not in e and "/private/" not in e and "docs/superpowers" not in e and "~/" not in e
    assert "AIT-" not in e and "Acuantia" not in e and "Looker" not in e and "Incise" not in e
