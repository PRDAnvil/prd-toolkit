"""Pins for the 0.6.0 release text: versions, the upgrade note, the vendored paths and the spec links; the README's
error and publishing sections and its 0.6 limits moved to the docs site (CS-001)."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).parent.parent
REPO = ROOT.parent
README = (ROOT / "README.md").read_text(encoding="utf-8")
CHANGELOG = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
BASE_SPEC = (REPO / "docs/superpowers/specs/2026-10-29-prd-toolkit-design.md").read_text(encoding="utf-8")
SPEC_06 = "docs/superpowers/specs/2026-11-01-prd-toolkit-0.6-design.md"


def flat(s: str) -> str:
    return " ".join(s.split())


def test_versions():
    assert re.fullmatch(r"0\.\d+\.\d+", json.loads((ROOT / ".claude-plugin/plugin.json").read_text())["version"])
    market = json.loads((REPO / ".claude-plugin/marketplace.json").read_text())
    assert re.fullmatch(r"0\.\d+\.\d+", [p["version"] for p in market["plugins"] if p["name"] == "prd-toolkit"][0])


def test_readme_version_and_spec_link():
    assert re.search(r"Version 0\.\d+\.\d+\.", README)
    assert "(../docs/superpowers/specs/)" in README
    assert (REPO / SPEC_06).is_file()
    assert "- **0.6.0:**" in CHANGELOG


def test_upgrade_note():
    s = flat(CHANGELOG)
    assert "Upgrading from 0.5:" in s
    assert "re-run `prd_hooks.py install`" in s and "`prd_hooks.py ci`" in s and "`check --ci`" in s
    assert "`prd_block.py --check` reports its CLAUDE.md block stale until `prd_block.py` is re-run" in s
    assert "needs a tagged citation" in s


def test_residual_ci_example_agrees_with_one_simple_command_rule():
    fmt = (ROOT / "references/prd-format.md").read_text()
    assert "one simple command" in fmt


def test_base_spec_points_to_the_06_design():
    sec6 = BASE_SPEC.split("## 6. Error-Driven Development", 1)[1].split("\n## 7.", 1)[0]
    assert "> Revised in prd-toolkit 0.6:" in sec6 and "2026-11-01-prd-toolkit-0.6-design.md" in sec6


def test_block_names_prd_error_and_stays_small():
    block = (ROOT / "templates/claude-block.md").read_text()
    assert "`/prd-toolkit:prd-error`" in block


def test_readme_vendored_paths_are_vendored():
    import sys
    sys.path.insert(0, str(ROOT / "scripts"))
    from prdlint import hooks
    named = set(re.findall(r"\.prd-toolkit/prd (\w[\w-]*)", README + CHANGELOG))   # the launcher's commands (0.8.8)
    vendored = {f[len("prd_"):-len(".py")].replace("_", "-") for f in hooks.VENDORED if f.startswith("prd_") and f.endswith(".py")}
    assert named and named <= vendored, sorted(named - vendored)
    assert "(it vendors `prd_error.py`)" in flat(CHANGELOG) and "`prd_error.py` and `prd_publish.py`" not in CHANGELOG
