"""Pins for the 0.8.14 release, the replay and the red run: the version, the commands table, the changelog entry, the
0.8.13 entry's open lines, and the priority plan's row; the README sections for the replay, the fourth resolution form
and the `One test` column moved to the docs site (CS-001)."""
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


def entry(version: str, before: str) -> str:
    c = CHANGELOG
    return flat(c[c.index(f"- **{version}:**"):c.index(f"- **{before}:**")])


def test_versions():
    plugin = json.loads((ROOT / ".claude-plugin/plugin.json").read_text())
    assert re.fullmatch(r"\d+\.\d+\.\d+", plugin["version"])  # the current release is pinned in the newest test_release_*.py
    d = plugin["description"]
    assert "a replay that proves a fix turned its test green" in d and "a 48-rule linter" in d
    market = json.loads((REPO / ".claude-plugin/marketplace.json").read_text())
    assert [(p["version"], p["description"]) for p in market["plugins"] if p["name"] == "prd-toolkit"] == [
        (plugin["version"], d)]
    assert (REPO / ".prd-toolkit/VERSION").read_text().strip() == plugin["version"]
    intro = flat(README[:README.index("\n## ")])
    assert f"Version {plugin['version']}." in intro and "`prd error replay`" in intro
    # the release has no design link in the README: its spec stays in the repository
    assert "0.8.14" not in README[README.index("Design: "):README.index("\n## ")].split("Version")[0]


def test_the_plugin_holds_what_it_held():
    skills = sorted(p.parent.name for p in (ROOT / "skills").glob("*/SKILL.md"))
    commands = sorted(p.stem for p in (ROOT / "commands").glob("*.md"))
    assert len(skills) == 12 and len(commands) == 13  # briefs: prd-brief (AC-281.1), briefing-requesters
    table = section("Commands and skills")
    for name in commands:
        assert f"`/prd-toolkit:{name}" in table, name


def test_the_commands_table_names_the_route_for_uncovered_code():
    row = next(l for l in section("Commands and skills").splitlines() if l.startswith("| `/prd-toolkit:prd-error"))
    assert "`/prd-toolkit:prd-build --fixes E-nnn`" in row and "`prd error resolve --red-run`" in row
    assert "code no adopted area covers" in row and "`prd error replay`" in row


def test_changelog_entry():
    e = entry("0.8.14", "0.8.13")
    for needle in ("`prd error replay`", "`--red-run`", "`One test`", "fixed in <commit>, red run <test id> [<level>]",
                   "9.0.0", "8.5.0", "8.4.0", "`error-replay`", "UJ-07", "FR-075", "FR-081", "E-017", "E-032", "E-033", "E-035",
                   "The lint rule count stays 41",
                   "**Upgrade:**", "hooks install docs/prd/<slug>", "from the 0.8.14 plugin", "commit `.prd-toolkit/`",
                   "before a ledger holds a fourth-form line", "The generated CI file is unchanged",
                   "only if it wants the replay", "`format: One test column (prd-toolkit 0.8.14)`",
                   "**Known limits:**", "E-034", "SIGTERM", "`GIT_INDEX_FILE`",
                   "**Evals:**", "`error-uncovered-code-red-run`", "`error-replay-finding-not-committed`",
                   "`handling-errors`", "evals/BASELINE.md"):
        assert needle in e, needle
    assert "/Users/" not in e and "/private/" not in e and "docs/superpowers" not in e


def test_the_0_8_13_entry_says_what_0_8_14_closed():
    e = entry("0.8.13", "0.8.12")
    assert "E-017 stays open" in e and "resolved in 0.8.14" in e
    assert "E-032 is open" in e and "fixed in 0.8.14" in e


def test_the_priority_plan_marks_it_delivered():
    plan = (REPO / "docs/superpowers/plans/2026-11-14-prd-toolkit-engine-ports.md").read_text(encoding="utf-8")
    row = next(l for l in plan.splitlines() if l.startswith("| 8 | **0.8.14** |"))
    assert "delivered" in row and "| done |" in row and "E-017" in row
    conversion = next(l for l in plan.splitlines() if "**Conversion:**" in l)
    assert conversion.startswith("| — | backlog |")
