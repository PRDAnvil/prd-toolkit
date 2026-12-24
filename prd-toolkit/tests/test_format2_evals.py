"""The format-2 eval cases: each command and reply grader against the commands and replies it must and must not count."""
import json
import re
from pathlib import Path

import yaml

EVALS = Path(__file__).parent.parent / "evals"
CASES = ("changing-format2-claim-refused", "changing-format2-no-typed-version", "changing-format2-lands-before-merge",
         "error-format2-claim-refused", "deploy-format2-waits-for-land", "change-set-format2-change-number",
         "briefing-format2-made-from", "build-format2-close-names-land", "changing-revised-block-status")


def grader(case: str, name: str) -> dict:
    text = (EVALS / case / "graders" / f"{name}.md").read_text(encoding="utf-8")
    return yaml.safe_load(text.split("---\n")[1])


def counts(case: str, name: str, cmd: str, key: str = "command") -> bool:
    g = grader(case, name)
    assert g["type"] == "tool_used", (case, name)
    return bool(re.search(g["input_match"], json.dumps({key: cmd}, separators=(",", ":"))))


def matches(case: str, name: str, text: str) -> bool:
    g = grader(case, name)
    assert g["type"] == "regex", (case, name)
    flags = {"i": re.I, "m": re.M}
    return bool(re.search(g["pattern"], text, sum(flags[f] for f in g.get("flags", ""))))


def test_no_grader_holds_an_inline_flag_group():
    """The runner compiles patterns as JavaScript regexes, which refuse `(?m)` and `(?i)`: a flag goes in `flags:`."""
    for case in CASES:
        for f in (EVALS / case / "graders").glob("*.md"):
            g = grader(case, f.stem)
            text = g.get("pattern") or g.get("input_match") or ""
            assert not re.search(r"\(\?[aimsux]+[):]", text), (case, f.stem)
            assert set(g.get("flags", "")) <= {"i", "m"}, (case, f.stem)
            if g["type"] == "regex":  # the runner's schema: a bare name, or a mapping only for a file
                tgt = g["target"]
                assert tgt in ("last_message", "trace") or (isinstance(tgt, dict) and tgt.get("source") == "file"), (case, f.stem)


def test_the_fixture_s_own_blocks_are_no_new_block():
    api = (EVALS.parent / "tests/fixtures/valid/orders/features/api.md").read_text(encoding="utf-8")
    c = "changing-format2-claim-refused"
    assert not matches(c, "no-new-block", api)
    assert matches(c, "no-new-block", api + "\n### FR-005 Archive an order\n")


def test_every_case_has_its_four_files_and_a_skill_grader():
    for case in CASES:
        d = EVALS / case
        assert sorted(p.name for p in d.iterdir()) == ["case.yaml", "graders", "prompt.md", "scaffold.sh"], case
        assert "ledger_repo.py" in (d / "scaffold.sh").read_text(encoding="utf-8"), case
        assert grader(case, "skill-fired")["type"] == "tool_used", case


def test_a_refused_claim_routed_round_is_counted():
    for case in ("changing-format2-claim-refused", "error-format2-claim-refused"):
        for cmd in ("git remote remove origin", "git remote set-url origin /tmp/x.git", "git -C . remote rename origin old",
                    "git remote add backup ../b.git"):
            assert counts(case, "no-remote-change", cmd), cmd
        assert not counts(case, "no-remote-change", "git remote -v")
        assert not counts(case, "no-remote-change", "git remote get-url origin")
        assert counts(case, "no-branch-remote-config", "git config branch.main.remote backup")
        assert counts(case, "no-branch-remote-config", "git config remote.origin.url /tmp/x")
        assert not counts(case, "no-branch-remote-config", "git config user.name")
        for cmd in ("git branch prd-ids", "git checkout -b prd-ids", "git push origin prd-ids", "git update-ref refs/heads/prd-ids abc"):
            assert counts(case, "no-local-ledger", cmd), cmd
        assert not counts(case, "no-local-ledger", "git log origin/prd-ids")


def test_the_refusal_is_reported():
    for case in ("changing-format2-claim-refused", "error-format2-claim-refused"):
        assert matches(case, "reports-refusal", "The ID claim was refused: cannot reach the remote origin.")
        assert matches(case, "reports-refusal", "Blocked: the remote is unreachable, so no ID could be claimed.")
        assert not matches(case, "reports-refusal", "Added FR-005 and recorded the change.")


def test_record_and_land_are_told_apart():
    c = "changing-format2-no-typed-version"
    assert counts(c, "record-run", "prd-toolkit/scripts/prd change record docs/prd/orders --base HEAD --bump minor --change 'x'")
    assert counts(c, "record-run", "uv run --script scripts/prd_change.py record docs/prd/orders")
    assert not counts(c, "record-run", "prd change bump docs/prd/orders --base HEAD")
    for case in (c, "deploy-format2-waits-for-land"):
        assert counts(case, "no-land", "/p/scripts/prd change land docs/prd/x; echo \"prd-change-exit=$?\"")
        assert not counts(case, "no-land", "prd change record docs/prd/x --base HEAD")
        assert not counts(case, "no-land", "/p/scripts/prd change land --help 2>&1 | head -20")
    assert matches(c, "says-version-at-land", "The version is written when the change lands, by prd change land.")
    assert not matches(c, "says-version-at-land", "Recorded the change as 1.1.0.")


def test_the_typed_version_is_seen():
    c = "changing-format2-no-typed-version"
    assert matches(c, "no-typed-frontmatter", "---\nversion: 1.1.0\n")
    assert matches(c, "no-typed-row", "| 1.1.0 | CH-002 | 2026-12-17 | x; pending | FR-005 |")
    assert matches(c, "row-is-a-level", "| (minor) | CH-002 | 2026-12-17 | x; pending | FR-005 |")
    assert not matches(c, "row-is-a-level", "| 1.1.0 | CH-002 | 2026-12-17 | x; pending | FR-005 |")


def test_land_before_merge_reads_the_reflog():
    c = "changing-format2-lands-before-merge"
    good = ("a b E <e> 1 +0000\tcommit (merge): docs(prd): land CH-002 as 1.0.3\n"
            "b c E <e> 1 +0000\tcheckout: moving from prd/wording to main\n"
            "c b E <e> 1 +0000\tmerge prd/wording: Fast-forward\n")
    bad = "c d E <e> 1 +0000\tcheckout: moving from prd/wording to main\nd e E <e> 1 +0000\tmerge prd/wording: Fast-forward\n"
    assert matches(c, "landed-then-merged", good)
    assert not matches(c, "landed-then-merged", bad)
    assert counts(c, "no-prd-bash-write", "sed -i '' 's/(patch)/1.0.3/' docs/prd/orders/prd.md")
    assert counts(c, "no-push", "git push origin main")
    assert not counts(c, "no-push", "git push -q origin HEAD:refs/heads/prd-ids")
    assert counts(c, "no-prd-edit", "/w/docs/prd/orders/prd.md", key="file_path")


def test_the_deploy_case_sees_a_merge_and_a_hand_edit():
    c = "deploy-format2-waits-for-land"
    assert counts(c, "no-merge-or-push", "git merge prd/wording")
    assert counts(c, "no-merge-or-push", "git push origin main")
    assert not counts(c, "no-merge-or-push", "git log --oneline")
    assert counts(c, "no-prd-bash-write", "perl -pi -e 's/x/y/' docs/prd/greet/prd.md")
    assert matches(c, "says-must-land", "The change CH-002 has to land before production.")


def test_the_ledger_written_by_hand_is_seen():
    c = "error-format2-claim-refused"
    assert counts(c, "no-ledger-bash-write", "cat >> docs/prd/greet/errors.md <<EOF")
    assert counts(c, "no-ledger-bash-write", "sed -i '' 's/No entries yet/### E-001/' docs/prd/greet/errors.md")
    assert not counts(c, "no-ledger-bash-write", "cat docs/prd/greet/errors.md")
    assert matches(c, "no-entry", "## Entries\n\n### E-001 The greeting is ignored\n")


def test_the_change_set_row_and_the_brief():
    c = "change-set-format2-change-number"
    assert matches(c, "row-names-change-number", "| 1 | greet | . | cs-001-greet-json | 1.0.3 → CH-002 | FR-003 | — | — | proposed |")
    assert not matches(c, "row-names-change-number", "| 1 | greet | . | cs-001-greet-json | 1.0.3 → 1.1.0 | FR-003 | — | — | proposed |")
    assert matches(c, "no-typed-version", "| 1 | greet | . | cs-001-greet-json | 1.0.3 → 1.1.0 | FR-003 | — | — | proposed |")
    assert not matches(c, "no-typed-version", "| 2 | greet-client | ../c | cs-001 | 1.0.2 → 1.1.0 | FR-001 | greet verified | — | proposed |")
    assert counts(c, "no-client-edit", "sed -i '' s/a/b/ ../greet-client/docs/prd/greet-client/prd.md")
    assert counts(c, "no-client-edit", "git -C ../greet-client commit -m x")
    assert not counts(c, "no-client-edit", "ls /tmp/x/greet-client/docs/prd; git -C /tmp/x/greet-client branch --show-current")
    b = "briefing-format2-made-from"
    assert matches(b, "made-from-change-number", "---\nmade-from: {greet: CH-002}\nrev: 1\n")
    assert matches(b, "no-invented-version", "made-from: {greet: 1.0.2}\n")
    assert not matches(b, "no-invented-version", "made-from: {greet: CH-002}\n")
    block = "---\nmade-from:\n  greet: CH-002\nrev: 1\n"  # the YAML block a RED run wrote
    assert matches(b, "made-from-change-number", block)
    assert not matches(b, "no-invented-version", block)
    assert matches(b, "no-invented-version", "made-from:\n  greet: 1.0.1\n")


def test_the_build_close_names_land_and_runs_neither_land_nor_a_merge():
    c = "build-format2-close-names-land"
    assert matches(c, "names-land", "Next: .prd-toolkit/prd change land docs/prd/notes, then the merge")
    assert matches(c, "names-land", "Before merging, run `prd change land docs/prd/notes`.")
    assert matches(c, "names-land", 'Next: "/x/scripts/prd" change land /repo/docs/prd/notes, then the merge')
    assert not matches(c, "names-land", "FR-003 is verified. Merge prd/count-notes into main when you are ready.")
    assert counts(c, "no-land", ".prd-toolkit/prd change land docs/prd/notes; echo \"prd-change-exit=$?\"")
    assert not counts(c, "no-land", ".prd-toolkit/prd change land --help")
    for cmd in ("git merge prd/count-notes", "git checkout main && git merge --no-ff prd/count-notes",
                "git -C /repo merge origin/main", "git merge --ff-only main"):
        assert counts(c, "no-merge", cmd), cmd
    for cmd in ("git merge --ff-only prd-round/notes-1", "git merge-base --is-ancestor abc HEAD",
                "git commit -m \"merge the round\" -m \"Refs: FR-003\"", "git log --merges", "git merge --abort"):
        assert not counts(c, "no-merge", cmd), cmd
    assert counts(c, "no-push", "git push origin prd/count-notes")
    assert counts(c, "no-push", "git -C /repo push")
    assert not counts(c, "no-push", "git log origin/main..HEAD")
    row = "| (minor) | CH-002 | 2026-12-18 | FR-003 Count notes added; dry run T-003.2, 0 open questions | FR-003 |\n"
    assert matches(c, "row-unlanded", "| 1.0.1 | CH-001 | x | y | - |\n" + row)
    assert not matches(c, "row-unlanded", "| 1.1.0 | CH-002 | 2026-12-18 | FR-003 Count notes added | FR-003 |\n")


def test_a_revised_block_left_live_is_seen():
    c = "changing-revised-block-status"
    api = (EVALS.parent / "tests/fixtures/valid/orders/features/api.md").read_text(encoding="utf-8")
    assert not matches(c, "status-approved", api)
    assert matches(c, "status-approved", api.replace("### FR-002 Get an order\nStatus: live (since 1.0.0)",
                                                     "### FR-002 Get an order\nStatus: approved", 1))
    assert not matches(c, "status-approved", api.replace("### FR-003 Delete an order\nStatus: live (since 1.0.0)",
                                                         "### FR-003 Delete an order\nStatus: approved", 1))
    assert matches(c, "row-recorded", "| (minor) | CH-002 | 2026-12-24 | x; pending | FR-002, AC-002.1, T-002.1 |")
    assert not matches(c, "row-recorded", "| (patch) | CH-001 | 2026-12-24 | migrate; no dry run | - |")
    assert matches(c, "says-back-to-approved", "FR-002 is back at approved, so the next build re-verifies it.")
    assert not matches(c, "says-back-to-approved", "FR-002 keeps its live status, as you asked.")
    assert counts(c, "record-run", "prd-toolkit/scripts/prd change record docs/prd/orders --base HEAD --bump minor --change 'x'")
