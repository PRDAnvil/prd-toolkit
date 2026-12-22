"""The skills' text for a format-2 PRD: IDs claimed first, change numbers in place of versions, `land` before merge.

Each pinned line answers a failure the format-2 eval cases showed (evals/baselines/*.md, 0.8.43 format 2)."""
import re
from pathlib import Path

ROOT = Path(__file__).parent.parent
CHANGING = ROOT / "skills/changing-prds/SKILL.md"
BUILD = ROOT / "skills/building-from-prds/SKILL.md"
BUILD_RUN = ROOT / "skills/building-from-prds/running-a-build.md"
COORD = ROOT / "skills/coordinating-prds/SKILL.md"
CS_RUN = ROOT / "skills/coordinating-prds/running-a-change-set.md"


def flat(path: Path) -> str:
    return " ".join(path.read_text(encoding="utf-8").split())


def section(path: Path, heading: str) -> str:
    text = path.read_text(encoding="utf-8")
    body = text.split(f"\n{heading}\n", 1)[1]
    return " ".join(re.split(r"\n## ", body, maxsplit=1)[0].split())


def description(path: Path) -> str:
    return re.search(r"^description: (.*)$", path.read_text(encoding="utf-8"), re.M).group(1)


def test_changing_prds_fires_on_a_merge_of_a_format_2_branch():
    d = description(CHANGING)
    assert "a branch that changed a format-2 PRD is merged, landed (prd change land) or opened as a pull request" in d
    assert len(d) < 1000


def test_the_format_2_section_says_claim_then_write_and_never_route_round_a_refusal():
    t = section(CHANGING, "## A format-2 PRD")
    assert "Claim first, then write" in t
    assert "never write an ID that no claim printed" in t
    for word in ("add, remove, rename or repoint a remote", "`branch.<trunk>.remote`", "`prd-ids` branch"):
        assert word in t, word


def test_the_format_2_section_says_no_branch_writes_a_version():
    t = section(CHANGING, "## A format-2 PRD")
    assert "No branch writes a version" in t
    for name in ("`(removed in CH-nnn)`", "`Status: removed (since CH-nnn)`", "`docs(prd): approve <slug> CH-nnn`",
                 "`<base> → CH-nnn`"):
        assert name in t, name
    assert "never run `land` early to make it appear" in t


def test_land_is_the_last_step_before_merge():
    t = section(CHANGING, "## A format-2 PRD")
    assert "Landing is the last step before merge" in t
    assert '<scripts>/prd change land docs/prd/<slug>; echo "prd-change-exit=$?"' in t
    assert "finish the merge, commit it and run land again" in t
    assert "Never resolve §14 or the frontmatter by hand" in t
    steps = flat(CHANGING)
    assert "On a format-2 PRD `ids next` claims the ID on the ID ledger first" in steps
    assert "(`<CH-nnn>` in place of `<version>` on a format-2 PRD)" in steps
    assert "the change still has to land before its branch merges" in steps


def test_the_observed_failures_are_red_flags():
    t = section(CHANGING, "## Red Flags - STOP")
    assert "so the script gave me AC-005.4–.6" in t
    assert "CH-002 isn't landed as a version yet" in t
    assert "`land` refused to run on the uncommitted tree" in t
    r = section(CHANGING, "## Common Rationalizations")
    assert "`land` is the last step before every merge" in r


def test_the_build_close_names_land_and_never_runs_it():
    t = flat(BUILD_RUN)
    assert "`Next: <scripts>/prd change land docs/prd/<slug>, then the merge`" in t
    assert "The build never runs `land` and never merges" in t
    assert "CH-002 isn't landed as a version yet" in flat(BUILD)


def test_a_format_2_change_set_row_takes_the_change_number():
    t = flat(CS_RUN)
    assert "its row takes that number, `version=<CH-nnn>`, and reads `<base> → CH-nnn`" in t
    assert "Never work out a version from the level (`1.0.3 → 1.1.0`) and set it" in t
    assert "once it has landed, set its row to the version `land` printed" in t
    c = flat(COORD)
    assert "greet version=1.1.0 ids=FR-003" in c and "Its row is `version=CH-002`" in c
