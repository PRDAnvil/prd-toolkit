"""prd-grammar: references/contract-types.md (test-cases/prd-grammar.yaml, FR-308)."""

from __future__ import annotations

import re

import pytest

from prd_grammar_support import (
    EX,
    LINT,
    PLUGINS_SUPERPOWERS,
    REF,
    S0,
    KnownFailure,
    check_known,
    holds_flat,
    lacks,
    lacks_flat,
    lines_in_order,
    matches_any_line,
    stdout_lines,
)


def test_examples_in_order():
    """@prd T-308.1"""
    lines_in_order(REF("contract-types.md"), [
        "# file: contracts/openapi.yaml", "-- file: contracts/schema.sql", "<!-- file: contracts/events.md -->",
        "# file: contracts/errors.yaml", "# file: contracts/permissions.yaml", "# file: contracts/config.yaml",
        "# file: contracts/data-classification.yaml", "# file: contracts/dependencies/geocoder.yaml",
        "# file: contracts/outline.yaml",
    ])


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
    lines_in_order(REF("contract-types.md"), [
        "## openapi", "## schema", "## events", "## errors", "## permissions", "## config", "## classification",
        "## dependencies", "## fixtures", "## pack", "## outline", "## components", "## custom", "## Observability",
    ])


def test_custom_section_sentences():
    """@prd T-308.5"""
    text = REF("contract-types.md")
    holds_flat(text, ["A row whose glob matches no file is a `contracts-valid` violation.", "only top-level keys count",
                      "`view.field`", "`.yaml` files under `contracts/`"])
    lacks_flat(text, ["is skipped"])


@pytest.mark.xfail(strict=True, raises=KnownFailure)
def test_custom_example_validator_can_fail():
    """@prd T-308.6 known-failing E-107"""
    text = REF("contract-types.md")
    bad = '`python3 -c "import sys; sys.exit(0)"`'
    # symptom: the file holds `` `python3 -c "import sys; sys.exit(0)"` `` (one space just inside the double
    # backticks dropped)
    check_known(lambda: lacks(text, [bad]), [bad in text], "E-107")
