"""prd-grammar: references/contract-types.md (test-cases/prd-grammar.yaml, FR-308)."""

from __future__ import annotations

import re
import subprocess

import pytest

from prd_grammar_support import (
    EX,
    H2,
    LINT,
    PLUGINS_SUPERPOWERS,
    REF,
    S0,
    SECTION,
    KnownFailure,
    cells,
    flat,
    matches_any_line,
    run_env,
    stdout_lines,
    tables,
)


def test_examples_in_order():
    """@prd T-308.1"""
    assert [p for p, _ in EX()] == [
        "contracts/openapi.yaml", "contracts/schema.sql", "contracts/events.md", "contracts/errors.yaml",
        "contracts/permissions.yaml", "contracts/config.yaml", "contracts/data-classification.yaml",
        "contracts/dependencies/geocoder.yaml", "contracts/outline.yaml",
    ]


def test_examples_are_lint_valid(tmp_path):
    """@prd T-308.2"""
    orders = S0(tmp_path)
    rx = re.compile(r"(?m)^\S+:\d+: contracts-valid: ")
    for path, text in EX():
        target = orders / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(text.encode("utf-8"))
        r = LINT(tmp_path, "docs/prd/orders", PLUGINS_SUPERPOWERS)
        out = r.stdout.decode("utf-8")
        assert rx.search(out) is None, (path, out)


def test_errors_example_without_metric_is_refused(tmp_path):
    """@prd T-308.3"""
    orders = S0(tmp_path)
    blocks = [t for p, t in EX() if p == "contracts/errors.yaml"]
    assert len(blocks) == 1, f"setup: {len(blocks)} EX blocks for contracts/errors.yaml"
    lines = blocks[0].split("\n")
    hits = [i for i, ln in enumerate(lines) if ln == "  metric: orders_not_found_total"]
    assert len(hits) == 1, f"setup: {len(hits)} lines `  metric: orders_not_found_total`, not one"
    del lines[hits[0]]
    (orders / "contracts" / "errors.yaml").write_bytes("\n".join(lines).encode("utf-8"))
    r = LINT(tmp_path, "docs/prd/orders", PLUGINS_SUPERPOWERS)
    out = stdout_lines(r)
    assert r.returncode == 1, (r.returncode, out)
    assert matches_any_line(r"re:^docs/prd/orders/contracts/errors\.yaml:\d+: contracts-valid: ", out), out


def test_contract_types_headings():
    """@prd T-308.4"""
    assert H2(REF("contract-types.md")) == [
        "openapi", "schema", "events", "errors", "permissions", "config", "classification", "dependencies",
        "fixtures", "pack", "outline", "components", "custom", "Observability",
    ]


def test_custom_section_sentences():
    """@prd T-308.5"""
    text = flat(SECTION(REF("contract-types.md"), "custom"))
    for h in ["A row whose glob matches no file is a `contracts-valid` violation.", "only top-level keys count",
              "`view.field`", "`.yaml` files under `contracts/`"]:
        assert h in text, h
    assert "is skipped" not in text


@pytest.mark.xfail(strict=True, raises=KnownFailure)
def test_custom_example_validator_can_fail(tmp_path):
    """@prd T-308.6 known-failing E-107"""
    found = tables(SECTION(REF("contract-types.md"), "custom"))
    assert len(found) == 1, f"setup: {len(found)} tables in the custom section, not one"
    header = cells(found[0][0])
    rows = [cells(r) for r in found[0][2:]]
    assert "Validator" in header, header
    assert len(rows) == 1, f"setup: {len(rows)} data rows, not one"
    v = rows[0][header.index("Validator")].replace("`", "")
    broken = tmp_path / "contracts" / "custom" / "broken.lkml"
    broken.parent.mkdir(parents=True)
    broken.write_text("this is not lookml\n", encoding="utf-8")
    r = subprocess.run(["sh", "-c", f"{v} contracts/custom/broken.lkml"], cwd=tmp_path, capture_output=True,
                       stdin=subprocess.DEVNULL, env=run_env())
    if v == 'python3 -c "import sys; sys.exit(0)"' and r.returncode == 0:
        raise KnownFailure(f"E-107: the example validator {v!r} exits 0")
    assert r.returncode != 0, (v, r.returncode)
