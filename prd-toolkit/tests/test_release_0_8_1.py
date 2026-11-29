"""Pins for the 0.8.1 release text: versions, the changelog, the format reference and the spec's Revisions; the README's
machine interface and its 0.8.1 limits moved to the docs site (CS-001)."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).parent.parent
REPO = ROOT.parent
README = (ROOT / "README.md").read_text(encoding="utf-8")
CHANGELOG = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
FORMAT = (ROOT / "references/prd-format.md").read_text(encoding="utf-8")
SPEC_REL = "docs/superpowers/specs/2026-11-03-prd-toolkit-0.8.1-design.md"
SPEC = (REPO / SPEC_REL).read_text(encoding="utf-8")


def flat(s: str) -> str:
    return " ".join(s.split())


def test_versions():
    plugin = json.loads((ROOT / ".claude-plugin/plugin.json").read_text())
    assert re.fullmatch(r"\d+\.\d+\.\d+", plugin["version"])  # the current release is pinned in the newest test_release_*.py
    market = json.loads((REPO / ".claude-plugin/marketplace.json").read_text())
    assert [p["version"] for p in market["plugins"] if p["name"] == "prd-toolkit"] == [plugin["version"]]
    assert re.search(r"Version \d+\.\d+\.\d+\.", README)
    assert "(../docs/superpowers/specs/)" in README


def test_changelog_entry_names_the_json_break_and_fr_014():
    c = CHANGELOG
    assert c.index("- **0.8.1:**") < c.index("- **0.8.0:**")
    e = flat(c[c.index("- **0.8.1:**"):c.index("- **0.8.0:**")])
    for needle in ("`prd_status.py --json` and `prd_context.py --json` printed a bare JSON list",
                   '`{"interface": 1, "kind": …}`', "anything that parses them must change",
                   "FR-014", "`--json`", "`--interface`", "4.0.0", "prd_change.py", "prd_gates.py",
                   "/prd-change --review", "prd_hooks.py install", "`.prd-review.json`", "No PRD needs an edit"):
        assert needle in e, needle


def test_format_documents_uj_pending_and_the_verdict():
    f = flat(FORMAT)
    six = flat(FORMAT[FORMAT.index("6. IDs are never reused."):FORMAT.index("## Test cases")])
    assert "The next free UJ number is the highest UJ number in the PRD, removed ones included, plus 1, written with two digits (`UJ-03`)" in six
    assert "`prd_change.py ids next <prd dir>" in six
    for needle in ("`<change>; pending`", "`prd_change.py record`", "`prd_change.py approve`",
                   "`.prd-review.json`", "never committed", "git-ignored"):
        assert needle in f, needle


def test_spec_revisions_name_each_ruling():
    head = SPEC[:SPEC.index("## 1. Scope")]
    assert "> **Revisions.**" in head
    rev = flat(re.sub(r"^> ?", "", head, flags=re.M))
    for needle in (
        "bare JSON list",                                            # status/context --json break
        "one entry per item",                                        # context parts
        "`unsupported interface <N>; this toolkit speaks 1`",        # lint/trace findings, --json=N
        '`"dir"`',
        "`<change>; pending`",                                       # §14 record token
        "two digits",                                                # ids next UJ
        "`change.BUMP_RULES`",                                       # bump rules as applied
        "`change.contract_items`",                                   # contract items
        "`docs(prd): approve <slug> <version>`",                     # approve commit
        "`prd_deploy.py confirm <prd dir> --run ID --step N --reply TEXT`",  # deploy argv, adoption items
        '`"items"`',
        "0.8.2 decision-inbox spec §6 (Ivan, 2026-11-04)",           # gate changes
        "(R7)", "(R8)", "(R9)", "(R11)", "(R12)", "(R16)", "(R17)", "(R18)",
    ):
        assert needle in rev, needle


# --- final review: R19, .gitignore, the descriptions ---

def test_upgrade_note_commits_gitignore_with_the_vendored_copy():
    c = CHANGELOG
    e = flat(c[c.index("- **0.8.1:**"):c.index("- **0.8.0:**")])
    assert "commit `.gitignore` along with `.prd-toolkit/`" in e


def test_spec_answer_commits_and_revision_r19():
    answer = flat(SPEC[SPEC.index("### `answer`"):SPEC.index("### `prd_confirm.py answer`")])
    for needle in ("commits the owner's write", "`git commit -- <path>`", "`docs(prd): confirm E-nnn`",
                   "`docs(prd): sign off <T-id>`", "commits nothing", "exits 1", "`result.stderr`"):
        assert needle in answer, needle
    head = SPEC[:SPEC.index("## 1. Scope")]
    rev = flat(re.sub(r"^> ?", "", head, flags=re.M))
    assert "(R19)" in rev and "(R20)" in rev


def test_descriptions_name_the_machine_interface():
    plugin = json.loads((ROOT / ".claude-plugin/plugin.json").read_text())
    assert "a machine interface (JSON scripts for changes and gates)" in plugin["description"]
