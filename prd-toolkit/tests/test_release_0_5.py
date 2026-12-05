"""Pins for the 0.5.0 release text: the upgrade note and shell commands (R22); the Deploying section moved to the
docs site (CS-001)."""
import re
from pathlib import Path

ROOT = Path(__file__).parent.parent
README = (ROOT / "README.md").read_text(encoding="utf-8")
CHANGELOG = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
ROOT_README = (ROOT.parent / "README.md").read_text(encoding="utf-8")
SPEC = (ROOT.parent / "docs/superpowers/specs/2026-11-01-prd-toolkit-0.5-design.md").read_text(encoding="utf-8")
UPGRADE = ("Upgrading a 0.4 PRD: lint fails `runbook-steps` until each runbook step carries `(env: …)` and its "
           "labels, and `runbook-env` until Environments has a Production column; a patch bump with the §14 row "
           "`format: runbook steps (prd-toolkit 0.5)`.")


def flat(s: str) -> str:
    return " ".join(s.split())


def test_version_and_spec_link():
    assert re.search(r"Version 0\.\d+\.\d+\.", README)  # the 0.6 release pins the current one
    assert "(../docs/superpowers/specs/)" in README
    assert (ROOT.parent / "docs/superpowers/specs/2026-11-01-prd-toolkit-0.5-design.md").is_file()


def test_no_plugin_root_variable_in_shell_blocks():
    blocks = re.findall(r"```\n(.*?)```", README, re.S)
    assert blocks and not [b for b in blocks if "CLAUDE_PLUGIN_ROOT" in b]
    assert "~/.claude/plugins/cache/prdanvil/prd-toolkit/<version>/scripts/" in README
    assert "claude plugin list" in README


def test_upgrade_note_shows_both_runbooks():
    assert UPGRADE in flat(CHANGELOG)
    assert "1. Deploy the build with `./deploy.sh staging`, then run the system tests. (actor: agent)" in CHANGELOG
    assert "1. Deploy to staging (actor: agent) (env: staging)" in CHANGELOG


def test_changelog_and_command_row():
    assert "- **0.5.0:**" in CHANGELOG
    assert "| `/prd-toolkit:prd-deploy [--until <env>] [<run id>]` | `prd-toolkit:deploying-from-prds` |" in README


def test_root_readme_lists_deploy():
    assert "/prd-toolkit:prd-deploy" in ROOT_README and "deploying-from-prds" in ROOT_README


UPGRADE_SCRIPTS = ("After upgrading the plugin, run `prd_hooks.py install` from it again, so `.prd-toolkit/` gains "
                   "`prd_deploy.py`, `prd_drift.py`, `prd_block.py` and the block template "
                   "(`templates/claude-block.md`), then `prd_hooks.py ci` again for the manual deploy jobs. Until then "
                   "`prd_hooks.py check` reports the stale copy.")


def test_upgrade_note_revendors_and_regenerates_ci():
    assert UPGRADE_SCRIPTS in flat(CHANGELOG)
    assert UPGRADE_SCRIPTS in flat(SPEC.split("### Migration from 0.4", 1)[1].split("\n## ", 1)[0])


def test_spec_records_the_final_review():
    revisions = flat(SPEC.split("> **Revisions.**", 1)[1].split("\n## 1.", 1)[0].replace("\n>", "\n"))
    for needle in ("(R7)", "a `start` record", "a `resume` record", "a rollback `start` record",
                   "the PRD folder", "sha256 of `operations.md` and `testing.md`", "`<log dir>/.active`"):
        assert needle in revisions, needle
    limits = flat(SPEC.split("## 12. Known limits", 1)[1].split("\n## 13.", 1)[0])
    assert ("A step killed between its `start` record and its completion cannot be rolled back through the tool: "
            "`rollback` needs the step's `fail` record. Recovering it is 0.6.") in limits


def test_readmes_rule_counts_match_registry():
    import subprocess
    out = subprocess.run(["uv", "run", "--script", str(ROOT / "scripts/prd_lint.py"), "--list-rules"],
                         capture_output=True, text=True, check=True).stdout
    n = len(out.splitlines())
    found = 0
    for text in (README, ROOT_README):  # a CHANGELOG history line keeps the count of its own release (FR-272)
        for line in text.splitlines():
            for m in re.finditer(r"(\d+)[- ]rules?\b", line):
                found += 1
                assert int(m.group(1)) == n, line
    assert found >= 3  # the two intros' "a <n>-rule linter" and the root README's "checks <n> rules" (AC-272.1)
