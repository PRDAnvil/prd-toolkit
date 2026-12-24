"""Pins for the 0.8.53 release, a format-2 PRD names its trunk (FR-510, FR-511, FR-513, FR-515, FR-516, FR-517,
FR-547, FR-565, FR-305; #198): the version and the changelog entry."""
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
    e = entry("0.8.53", "0.8.52")
    for needle in ("(FR-510, FR-511, FR-513, FR-515, FR-516, FR-517, FR-547, FR-565, FR-305; #198)",
                   "a format-2 PRD names its trunk", "`trunk: <branch>`", "beside `format:`",
                   "A PRD with no `trunk:` line has the trunk `main` and behaves as before",
                   "`branch.<trunk>.remote`", "else `origin`",
                   "`no remote to claim on: set branch.<trunk>.remote or add the remote origin`",
                   "`prd change land` merges `<remote>/<trunk>`", "consecutive versions",
                   "`prd change check`", "`id-claimed`", "`prd change migrate --trunk <branch>`",
                   "`migrate: --trunk <branch> is not a branch a PRD can name as its trunk`",
                   "`the trunk <branch> is not a branch of <remote>; push it or name another trunk`",
                   "`the trunk <branch> is not a local branch; create it or name another trunk`",
                   "`'trunk: <value>' must be a git branch name`",
                   "`'trunk: prd-ids' names the ID ledger's branch, which no change merges into`",
                   "`trunk '<a>' differs from <folder>'s '<b>'; the PRDs of one repository share one trunk`",
                   "Lint reads no remote for this", "approval card", "a PRD change like any other",
                   "46.1.2", "49", "**Upgrade:**", "from the 0.8.53 plugin", "commit `.prd-toolkit/`",
                   "`prdlint/change.py`", "`prdlint/rules/structure.py`", "A PRD needs no change"):
        assert needle in e, needle
    assert "/Users/" not in e and "/private/" not in e and "docs/superpowers" not in e and "~/" not in e
    assert "AIT-" not in e and "Acuantia" not in e and "Looker" not in e and "Incise" not in e
