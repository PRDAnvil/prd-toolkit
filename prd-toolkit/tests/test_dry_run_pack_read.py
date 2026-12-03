"""The dry-run pass terms admit the one pack file the tester may read in a dry run (E-120).

prd-tester.md and testing-from-prds/SKILL.md let a dry run read the vendored pack's `pack.yaml`,
and the guard opens the packs folder (FR-330). The pass terms the caller judges a dry run by
(dry-run-prompt.md, dispatching.md step 5, authoring-prds phase 6) admitted only the PRD folder
and the run's own folder, so a dry run that read `pack.yaml`, as it was told it may, failed them.
"""
import re
from pathlib import Path

ROOT = Path(__file__).parent.parent
PACK_YAML = ".prd-toolkit/packs/<name>/pack.yaml"


def read(*parts: str) -> str:
    return ROOT.joinpath(*parts).read_text(encoding="utf-8")


def test_the_tester_may_read_pack_yaml_in_a_dry_run():
    rule = "in a dry run, only its `pack.yaml`"
    assert rule in read("agents", "prd-tester.md")
    assert rule in read("skills", "testing-from-prds", "SKILL.md")


def test_the_dry_run_prompt_pass_terms_admit_pack_yaml():
    terms = read("skills", "authoring-prds", "dry-run-prompt.md").split("```")[-1]
    passes = re.search(r"The dry run passes only when.*?Anything else fails it\.", terms, re.S).group(0)
    assert f"`{PACK_YAML}`" in passes


def test_dispatching_judges_a_dry_run_with_pack_yaml_admitted():
    text = read("skills", "testing-from-prds", "dispatching.md")
    judge = re.search(r"A dry run passes on the triage and pass terms.*?HARNESS CHOICES", text, re.S).group(0)
    assert "FILES READ inside the PRD folder" in judge
    assert "`pack.yaml`" in judge


def test_the_authoring_gate_admits_pack_yaml():
    row = next(line for line in read("skills", "authoring-prds", "SKILL.md").splitlines()
               if line.startswith("| 6 | **Test-agent dry run.**"))
    text, gate = row.rsplit(" | ", 1)
    assert "the tester's own rule keeps a dry run to the PRD folder and its dry-run directory;" not in text
    assert "`pack.yaml`" in text
    assert "FILES READ holds only paths under the PRD folder" in gate
    assert "`pack.yaml`" in gate
